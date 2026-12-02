from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_yasg.utils import swagger_auto_schema
from .forms import SignUpForm
from .serializers import UserProfileSerializer, WalletSerializer
from userapp.models import UserProfile, Wallet
from rest_framework import permissions
import logging

logger = logging.getLogger('userapp.views')


# --- HTML-страницы ---

def sign_up(request):
    form = SignUpForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        Wallet.for_user(user)
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        logger.info(f"New user created with ID {user.id}.")
        return redirect('book_list')
    return render(request, 'registration/sign_up.html', {'form': form})


@login_required
def wallet(request):
    user_wallet = Wallet.for_user(request.user)
    return render(request, 'userapp/wallet.html', {
        'wallet': user_wallet, 'transactions': user_wallet.transactions.all()[:50],
    })


# --- REST API ---

class WalletView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(WalletSerializer(Wallet.for_user(request.user)).data)


class UserProfileView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=UserProfileSerializer)
    def post(self, request):
        serializer = UserProfileSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            Wallet.for_user(user)
            refresh = RefreshToken.for_user(user)
            logger.info(f"New user created with ID {user.id}.")

            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user_id': user.id
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileDetails(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_profile(self, request):
        try:
            return UserProfile.objects.get(pk=request.user.pk)
        except UserProfile.DoesNotExist:
            return None

    def get(self, request):
        user = self.get_profile(request)
        if user is None:
            logger.warning(f"Failed to retrieve user. Profile for user {request.user.pk} not found.")
            return Response({"message": "User Not Found"}, status=404)

        serializer = UserProfileSerializer(user)
        return Response(serializer.data, status=200)

    @swagger_auto_schema(request_body=UserProfileSerializer)
    def put(self, request):
        user = self.get_profile(request)
        if user is None:
            logger.warning(f"Failed to update user. Profile for user {request.user.pk} not found.")
            return Response({"message": "User Not Found."}, status=404)

        if 'password' in request.data or 'is_superuser' in request.data or 'is_staff' in request.data:
            return Response({"message": "Changing password, is_superuser is not allowed."}, status=403)
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            logger.info(f"User with ID {user.id} updated successfully.")
            return Response(serializer.data, status=200)
        logger.error(f"Failed to update user with ID {user.id}: {serializer.errors}")
        return Response(serializer.errors, status=400)

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from bookapp.models import Book
from userapp.models import Wallet
from .models import ShoppingCart
from .serializers import CartQuantitySerializer, ShoppingCartSerializer
from .services import add_to_cart
import logging

logger = logging.getLogger('shoppingapp.views')


def parse_quantity(request):
    try:
        return max(1, int(request.POST.get('quantity', 1)))
    except ValueError:
        return 1


# --- HTML-страницы ---

@login_required
def cart(request):
    items = ShoppingCart.objects.filter(user=request.user).select_related('book__author', 'book__discount')
    return render(request, 'shoppingapp/cart.html', {
        'items': items,
        'total': sum(item.total for item in items),
        'wallet': Wallet.for_user(request.user),
    })


@login_required
@require_POST
def cart_add(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    add_to_cart(request.user, book, parse_quantity(request))
    messages.success(request, f'«{book.title}» добавлена в корзину.')
    next_url = request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}, request.is_secure()):
        return redirect(next_url)
    return redirect('cart')


@login_required
@require_POST
def cart_update(request, item_id):
    item = get_object_or_404(ShoppingCart, pk=item_id, user=request.user)
    item.quantity = parse_quantity(request)
    item.save(update_fields=['quantity'])
    return redirect('cart')


@login_required
@require_POST
def cart_remove(request, item_id):
    get_object_or_404(ShoppingCart, pk=item_id, user=request.user).delete()
    return redirect('cart')


# --- REST API ---

class ShoppingCartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart_items = ShoppingCart.objects.filter(user=request.user).select_related('book__discount')
        serializer = ShoppingCartSerializer(cart_items, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(request_body=ShoppingCartSerializer)
    def post(self, request):
        serializer = ShoppingCartSerializer(data=request.data)
        if serializer.is_valid():
            item = add_to_cart(request.user, serializer.validated_data['book'], serializer.validated_data['quantity'])
            return Response(ShoppingCartSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ShoppingCartDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=CartQuantitySerializer)
    def patch(self, request, item_id):
        item = get_object_or_404(ShoppingCart, pk=item_id, user=request.user)
        serializer = CartQuantitySerializer(data=request.data)
        if serializer.is_valid():
            item.quantity = serializer.validated_data['quantity']
            item.save(update_fields=['quantity'])
            return Response(ShoppingCartSerializer(item).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, item_id):
        item = get_object_or_404(ShoppingCart, pk=item_id, user=request.user)
        item.delete()
        return Response({"message": "ShoppingCart item has been successfully removed."}, status=status.HTTP_200_OK)

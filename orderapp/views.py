from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Order
from .serializers import OrderSerializer
from .services import CheckoutError, checkout
import logging

logger = logging.getLogger('orderapp.views')


def user_orders(user):
    return Order.objects.filter(user=user).prefetch_related('items__book')


# --- HTML-страницы ---

@login_required
@require_POST
def order_checkout(request):
    try:
        order = checkout(request.user)
    except CheckoutError as error:
        messages.error(request, str(error))
        return redirect('cart')
    logger.info(f'User {request.user.pk} paid order {order.pk} ({order.total}).')
    messages.success(request, f'Заказ №{order.pk} оплачен: списано {order.total} смн.')
    return redirect('order_list')


@login_required
def order_list(request):
    return render(request, 'orderapp/order_list.html', {'orders': user_orders(request.user)})


# --- REST API ---

class OrderView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = OrderSerializer(user_orders(request.user), many=True)
        return Response(
            data=serializer.data,
            status=status.HTTP_200_OK)

    @swagger_auto_schema(request_body=None, operation_description='Купить всё из корзины, оплатив из кошелька.')
    def post(self, request):
        try:
            order = checkout(request.user)
        except CheckoutError as error:
            return Response(data={'message': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            data=OrderSerializer(order).data,
            status=status.HTTP_201_CREATED)


class OrderDetail(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_pk):
        order = get_object_or_404(user_orders(request.user), pk=order_pk)
        return Response(OrderSerializer(order).data)

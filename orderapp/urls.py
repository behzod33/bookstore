from django.urls import path
from . import views


urlpatterns = [
    path('', views.OrderView.as_view(), name='order-view'),
    path('<int:order_pk>/', views.OrderDetail.as_view(), name='Order-Detail'),
]

html_urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('checkout/', views.order_checkout, name='order_checkout'),
]

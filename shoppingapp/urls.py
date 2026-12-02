from django.urls import path
from . import views

urlpatterns = [
    path('', views.ShoppingCartView.as_view(), name='shopping-cart-view'),
    path('<int:item_id>/', views.ShoppingCartDetailView.as_view(), name='shopping-cart-detail'),
]

html_urlpatterns = [
    path('', views.cart, name='cart'),
    path('add/<int:book_id>/', views.cart_add, name='cart_add'),
    path('<int:item_id>/update/', views.cart_update, name='cart_update'),
    path('<int:item_id>/remove/', views.cart_remove, name='cart_remove'),
]

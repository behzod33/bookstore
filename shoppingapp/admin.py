from django.contrib import admin
from .models import ShoppingCart


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'quantity')
    search_fields = ('user__username', 'book__title')

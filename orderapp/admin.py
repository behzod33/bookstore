from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('book', 'quantity', 'price')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'date_ordered', 'total')
    list_filter = ('date_ordered',)
    search_fields = ('user__username',)
    readonly_fields = ('user', 'total')
    inlines = [OrderItemInline]

from rest_framework import serializers
from .models import ShoppingCart


class ShoppingCartSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(min_value=1, default=1)
    book_title = serializers.CharField(source='book.title', read_only=True)
    price = serializers.DecimalField(source='book.final_price', max_digits=10, decimal_places=2, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = ShoppingCart
        fields = ['id', 'book', 'book_title', 'quantity', 'price', 'total']
        # уникальность (user, book) обеспечивает add_to_cart, а не валидатор
        validators = []


class CartQuantitySerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)

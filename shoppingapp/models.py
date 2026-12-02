from django.db import models
from django.contrib.auth.models import User
from bookapp.models import Book


class ShoppingCart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'book'], name='unique_cart_book')]

    def __str__(self):
        return f'{self.book} × {self.quantity}'

    @property
    def total(self):
        return self.book.final_price * self.quantity

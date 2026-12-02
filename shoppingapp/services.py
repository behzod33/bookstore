from django.db.models import F

from .models import ShoppingCart


def add_to_cart(user, book, quantity=1):
    """Кладёт книгу в корзину; если она уже там — увеличивает количество."""
    item, created = ShoppingCart.objects.get_or_create(user=user, book=book, defaults={'quantity': quantity})
    if not created:
        ShoppingCart.objects.filter(pk=item.pk).update(quantity=F('quantity') + quantity)
        item.refresh_from_db()
    return item

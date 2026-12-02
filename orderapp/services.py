from django.db import transaction

from bookapp.models import Inventory
from shoppingapp.models import ShoppingCart
from userapp.models import Wallet
from .models import Order, OrderItem


class CheckoutError(Exception):
    pass


@transaction.atomic
def checkout(user):
    """Покупает всё из корзины: списывает деньги с кошелька и книги со склада, создаёт заказ."""
    Wallet.for_user(user)
    wallet = Wallet.objects.select_for_update().get(user=user)
    items = list(ShoppingCart.objects.filter(user=user).select_related('book__discount'))
    if not items:
        raise CheckoutError('Корзина пуста.')

    stocks = Inventory.objects.select_for_update().in_bulk(
        [item.book.inventory_id for item in items if item.book.inventory_id]
    )
    for item in items:
        stock = stocks.get(item.book.inventory_id)
        # книга без складского учёта считается доступной без ограничений
        if stock is not None and stock.quantity < item.quantity:
            raise CheckoutError(f'«{item.book.title}»: в наличии только {stock.quantity} шт.')

    total = sum(item.total for item in items)
    if wallet.balance < total:
        raise CheckoutError(f'Недостаточно средств: нужно {total} смн., на балансе {wallet.balance} смн.')

    order = Order.objects.create(user=user, total=total)
    OrderItem.objects.bulk_create(
        OrderItem(order=order, book=item.book, quantity=item.quantity, price=item.book.final_price)
        for item in items
    )
    for item in items:
        stock = stocks.get(item.book.inventory_id)
        if stock is not None:
            stock.quantity -= item.quantity
            stock.save(update_fields=['quantity'])
    wallet.withdraw(total, f'Оплата заказа №{order.pk}')
    ShoppingCart.objects.filter(user=user).delete()
    return order

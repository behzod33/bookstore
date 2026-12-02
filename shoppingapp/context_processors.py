from django.db.models import Sum

from userapp.models import Wallet


def cart_summary(request):
    """Число книг в корзине и баланс кошелька для шапки сайта."""
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}
    return {
        'cart_count': user.cart_items.aggregate(n=Sum('quantity'))['n'] or 0,
        'wallet_balance': Wallet.for_user(user).balance,
    }

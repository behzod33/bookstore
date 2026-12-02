from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models

WELCOME_BONUS = Decimal('500.00')


class UserProfile(User):
    address = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=15)


class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f'{self.user.username}: {self.balance} смн.'

    @classmethod
    def for_user(cls, user):
        """Кошелёк пользователя; новый кошелёк сразу получает приветственный бонус."""
        wallet, created = cls.objects.get_or_create(user=user)
        if created:
            wallet.deposit(WELCOME_BONUS, 'Приветственный бонус')
        return wallet

    def deposit(self, amount, description):
        self.balance += amount
        self.save(update_fields=['balance'])
        self.transactions.create(amount=amount, description=description)

    def withdraw(self, amount, description):
        self.balance -= amount
        self.save(update_fields=['balance'])
        self.transactions.create(amount=-amount, description=description)


class WalletTransaction(models.Model):
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.amount:+} смн. — {self.description}'

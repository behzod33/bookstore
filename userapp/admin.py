from django.contrib import admin
from .models import UserProfile, Wallet, WalletTransaction


class WalletTransactionInline(admin.TabularInline):
    model = WalletTransaction
    extra = 0
    readonly_fields = ('amount', 'description', 'created_at')
    can_delete = False


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username',)
    inlines = [WalletTransactionInline]

    def save_model(self, request, obj, form, change):
        # ручное изменение баланса фиксируем в истории операций
        if change and 'balance' in form.changed_data:
            diff = obj.balance - form.initial['balance']
            super().save_model(request, obj, form, change)
            obj.transactions.create(amount=diff, description=f'Корректировка администратором {request.user}')
        else:
            super().save_model(request, obj, form, change)


admin.site.register(UserProfile)

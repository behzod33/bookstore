from datetime import date
from decimal import Decimal

from django.test import TestCase

from bookapp.models import Author, Book, Category, Genre, Inventory, Publisher
from shoppingapp.models import ShoppingCart
from userapp.models import UserProfile, Wallet
from .models import Order


class PurchaseTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title='Мастер и Маргарита', description='Роман.', published_date=date(1967, 1, 1),
            author=Author.objects.create(name='Михаил Булгаков'), publisher=Publisher.objects.create(name='Азбука'),
            genre=Genre.objects.create(name='Роман'), category=Category.objects.create(name='Классика'),
            inventory=Inventory.objects.create(quantity=3), price=Decimal('110.00'),
        )

    def sign_up(self):
        response = self.client.post('/account/sign-up/', {
            'username': 'buyer', 'email': 'buyer@example.com', 'first_name': '', 'last_name': '',
            'address': 'Душанбе', 'phone_number': '900000000',
            'password1': 'S3cret-pass!', 'password2': 'S3cret-pass!',
        })
        self.assertRedirects(response, '/')
        return UserProfile.objects.get(username='buyer')

    def test_guest_must_log_in(self):
        self.assertRedirects(self.client.get('/cart/'), '/account/login/?next=/cart/')
        response = self.client.post(f'/cart/add/{self.book.id}/')
        self.assertRedirects(response, f'/account/login/?next=/cart/add/{self.book.id}/')
        self.assertContains(self.client.get(f'/books/{self.book.id}/'), 'Войдите, чтобы купить')

    def test_sign_up_add_to_cart_and_buy(self):
        user = self.sign_up()
        self.assertEqual(Wallet.for_user(user).balance, Decimal('500.00'))
        self.assertContains(self.client.get('/'), '500,00 смн.')

        self.client.post(f'/cart/add/{self.book.id}/', {'quantity': 2})
        cart = self.client.get('/cart/')
        self.assertContains(cart, '220,00 смн.')

        response = self.client.post('/orders/checkout/')
        self.assertRedirects(response, '/orders/')
        order = Order.objects.get(user=user)
        self.assertEqual(order.total, Decimal('220.00'))
        self.assertEqual(order.items.get().quantity, 2)
        self.assertEqual(Wallet.for_user(user).balance, Decimal('280.00'))
        self.book.inventory.refresh_from_db()
        self.assertEqual(self.book.inventory.quantity, 1)
        self.assertFalse(ShoppingCart.objects.filter(user=user).exists())
        self.assertContains(self.client.get('/orders/'), 'Мастер и Маргарита')
        self.assertContains(self.client.get('/account/wallet/'), 'Оплата заказа')

    def test_not_enough_money_or_stock(self):
        user = self.sign_up()
        self.client.post(f'/cart/add/{self.book.id}/', {'quantity': 4})
        response = self.client.post('/orders/checkout/', follow=True)
        self.assertContains(response, 'в наличии только 3 шт.')

        self.book.inventory.quantity = 10
        self.book.inventory.save()
        response = self.client.post('/orders/checkout/', follow=True)  # 440 смн. — денег хватает
        self.assertEqual(Order.objects.count(), 1)

        self.client.post(f'/cart/add/{self.book.id}/', {'quantity': 1})
        response = self.client.post('/orders/checkout/', follow=True)  # осталось 60 смн.
        self.assertContains(response, 'Недостаточно средств')
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Wallet.for_user(user).balance, Decimal('60.00'))

    def test_cart_items_are_private(self):
        self.sign_up()
        self.client.post(f'/cart/add/{self.book.id}/')
        item = ShoppingCart.objects.get()
        self.client.post('/account/logout/')
        UserProfile.objects.create_user('other', password='S3cret-pass!')
        self.client.login(username='other', password='S3cret-pass!')
        self.assertEqual(self.client.post(f'/cart/{item.id}/remove/').status_code, 404)
        self.assertTrue(ShoppingCart.objects.filter(pk=item.pk).exists())

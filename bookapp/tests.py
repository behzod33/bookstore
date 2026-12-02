from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Author, Book, Category, Discount, Genre, Publisher


class BookStoreTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='Лев Толстой', biography='Русский писатель.')
        self.book = Book.objects.create(
            title='Война и мир', description='Роман-эпопея.', published_date=date(1869, 1, 1),
            author=self.author, publisher=Publisher.objects.create(name='Эксмо'),
            genre=Genre.objects.create(name='Роман'), category=Category.objects.create(name='Классика'),
            discount=Discount.objects.create(name='Осень', discount_percentage=Decimal('10')),
            price=Decimal('100.00'),
        )
        self.client_api = APIClient()

    def sign_up(self, username='reader'):
        response = self.client_api.post('/auth/sign-up/', {
            'username': username, 'password': 'S3cret-pass!', 'email': f'{username}@example.com',
            'address': 'Душанбе', 'phone_number': '900000000',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.client_api.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response.data

    def test_html_pages(self):
        response = self.client.get('/')
        self.assertContains(response, 'Война и мир')
        self.assertContains(response, '90,00')
        self.assertContains(self.client.get('/?q=толст'), 'Война и мир')
        self.assertNotContains(self.client.get('/?q=пушкин'), 'Война и мир')
        self.assertContains(self.client.get(f'/books/{self.book.id}/'), 'Русский писатель.')
        self.assertEqual(self.client.get('/books/999/').status_code, 404)

    def test_books_readable_by_anyone_writable_by_admin(self):
        response = self.client_api.get('/api/book/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]['final_price'], '90.00')
        self.assertEqual(self.client_api.get(f'/api/book/{self.book.id}/').status_code, 200)
        self.assertEqual(self.client_api.get('/api/book/authors/').data[0]['biography'], 'Русский писатель.')

        self.sign_up()
        self.assertEqual(self.client_api.delete(f'/api/book/{self.book.id}/').status_code, 403)

        admin = User.objects.create_superuser('admin', 'admin@example.com', 'pass')
        self.client_api.force_authenticate(admin)
        response = self.client_api.put(f'/api/book/{self.book.id}/', {'price': '120.00'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['price'], '120.00')

    def test_profile_and_jwt_sign_in(self):
        self.sign_up()
        profile = self.client_api.get('/auth/details/')
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data['address'], 'Душанбе')
        self.assertNotIn('password', profile.data)

        token = self.client_api.post('/auth/sign-in/', {'username': 'reader', 'password': 'S3cret-pass!'})
        self.assertEqual(token.status_code, 200)
        self.assertIn('access', token.data)

    def test_cart_order_review_comments(self):
        self.sign_up()
        cart = self.client_api.post('/api/shop/', {'book': self.book.id, 'quantity': 2}, format='json')
        self.assertEqual(cart.status_code, 201, cart.data)
        self.client_api.post('/api/shop/', {'book': self.book.id}, format='json')
        cart_items = self.client_api.get('/api/shop/').data
        self.assertEqual(len(cart_items), 1)
        self.assertEqual(cart_items[0]['quantity'], 3)
        self.assertEqual(cart_items[0]['total'], '270.00')

        order = self.client_api.post('/api/order/')
        self.assertEqual(order.status_code, 201, order.data)
        self.assertEqual(order.data['total'], '270.00')
        self.assertEqual(self.client_api.get('/api/wallet/').data['balance'], '230.00')
        self.assertEqual(self.client_api.get('/api/shop/').data, [])
        self.assertEqual(len(self.client_api.get('/api/order/').data), 1)

        review = self.client_api.post('/api/review/', {'book': self.book.id, 'rating': 5, 'comment': 'Шедевр'},
                                      format='json')
        self.assertEqual(review.status_code, 201, review.data)
        bad = self.client_api.post('/api/review/', {'book': self.book.id, 'rating': 9, 'comment': '?'},
                                   format='json')
        self.assertEqual(bad.status_code, 400)

        root = self.client_api.post(f'/api/comment/{self.book.id}/', {'comment_text': 'Кто читал?'}, format='json')
        self.assertEqual(root.status_code, 201, root.data)
        reply = self.client_api.post(f'/api/comment/{self.book.id}/',
                                     {'comment_text': 'Я!', 'parent': root.data['id']}, format='json')
        self.assertEqual(reply.status_code, 201, reply.data)
        tree = self.client_api.get(f'/api/comment/{self.book.id}/').data
        self.assertEqual(len(tree), 1)
        self.assertEqual(tree[0]['replies'][0]['comment_text'], 'Я!')

        # чужие объекты удалить нельзя
        self.sign_up('other')
        self.assertEqual(self.client_api.get(f"/api/order/{order.data['id']}/").status_code, 404)
        self.assertEqual(self.client_api.delete(f"/api/comment/detail/{root.data['id']}/").status_code, 404)

    def test_swagger(self):
        self.assertEqual(self.client.get('/swagger/?format=openapi').status_code, 200)

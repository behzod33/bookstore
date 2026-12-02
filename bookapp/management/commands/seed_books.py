from datetime import date
from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from bookapp.models import Author, Book, Category, Discount, Genre, Inventory, Publisher

AUTHORS = {
    'Лев Толстой': 'Русский писатель (1828–1910), автор романов «Война и мир» и «Анна Каренина».',
    'Фёдор Достоевский': 'Русский писатель (1821–1881), классик психологического романа.',
    'Александр Пушкин': 'Русский поэт и писатель (1799–1837), основоположник современного русского литературного языка.',
    'Михаил Булгаков': 'Русский писатель и драматург (1891–1940), автор «Мастера и Маргариты».',
    'Садриддин Айни': 'Таджикский писатель и учёный (1878–1954), основоположник современной таджикской литературы.',
    'Джордж Оруэлл': 'Английский писатель (1903–1950), автор антиутопий «1984» и «Скотный двор».',
    'Антуан де Сент-Экзюпери': 'Французский писатель и лётчик (1900–1944).',
}

COVERS_DIR = Path(__file__).resolve().parents[2] / 'seed_covers'

COVERS = {
    'Война и мир': 'war-and-peace.jpg',
    'Анна Каренина': 'anna-karenina.jpg',
    'Преступление и наказание': 'crime-and-punishment.jpg',
    'Евгений Онегин': 'eugene-onegin.jpg',
    'Мастер и Маргарита': 'master-and-margarita.jpg',
    'Бухара': 'bukhara.jpg',
    '1984': '1984.jpg',
    'Маленький принц': 'little-prince.jpg',
}

# title, author, genre, category, publisher, year, price, discount, quantity, description
BOOKS = [
    ('Война и мир', 'Лев Толстой', 'Роман', 'Классика', 'Эксмо', 1869, '120.00', 'Осенняя скидка', 12,
     'Роман-эпопея о русском обществе в эпоху войн против Наполеона.'),
    ('Анна Каренина', 'Лев Толстой', 'Роман', 'Классика', 'АСТ', 1878, '95.00', None, 8,
     'История любви замужней женщины и офицера Вронского.'),
    ('Преступление и наказание', 'Фёдор Достоевский', 'Роман', 'Классика', 'Эксмо', 1866, '85.00', None, 15,
     'Студент Раскольников совершает убийство и переживает его последствия.'),
    ('Евгений Онегин', 'Александр Пушкин', 'Поэзия', 'Классика', 'АСТ', 1833, '60.00', 'Осенняя скидка', 20,
     'Роман в стихах — «энциклопедия русской жизни».'),
    ('Мастер и Маргарита', 'Михаил Булгаков', 'Роман', 'Классика', 'Азбука', 1967, '110.00', None, 10,
     'Воланд и его свита посещают Москву 1930-х годов.'),
    ('Бухара', 'Садриддин Айни', 'Мемуары', 'Восточная литература', 'Ирфон', 1949, '75.00', None, 6,
     'Воспоминания о жизни в Бухаре конца XIX века.'),
    ('1984', 'Джордж Оруэлл', 'Антиутопия', 'Зарубежная проза', 'АСТ', 1949, '90.00', 'Осенняя скидка', 14,
     'Тоталитарное государство, где Большой Брат следит за каждым.'),
    ('Маленький принц', 'Антуан де Сент-Экзюпери', 'Сказка', 'Зарубежная проза', 'Азбука', 1943, '50.00', None, 25,
     'Философская сказка о Маленьком принце, путешествующем по планетам.'),
]


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными книгами (повторный запуск ничего не дублирует).'

    def handle(self, *args, **options):
        discount, _ = Discount.objects.get_or_create(
            name='Осенняя скидка', defaults={'discount_percentage': Decimal('15')}
        )
        created = covered = 0
        for title, author, genre, category, publisher, year, price, discount_name, quantity, description in BOOKS:
            book = Book.objects.filter(title=title).first()
            if book is None:
                book = Book.objects.create(
                    title=title,
                    description=description,
                    published_date=date(year, 1, 1),
                    author=Author.objects.get_or_create(name=author, defaults={'biography': AUTHORS[author]})[0],
                    publisher=Publisher.objects.get_or_create(name=publisher)[0],
                    genre=Genre.objects.get_or_create(name=genre)[0],
                    category=Category.objects.get_or_create(name=category)[0],
                    discount=discount if discount_name else None,
                    inventory=Inventory.objects.create(quantity=quantity),
                    price=Decimal(price),
                )
                created += 1
            if not book.cover_image:
                with open(COVERS_DIR / COVERS[title], 'rb') as f:
                    book.cover_image.save(COVERS[title], File(f))
                covered += 1
        self.stdout.write(self.style.SUCCESS(
            f'Добавлено книг: {created}, обложек: {covered}, всего в базе: {Book.objects.count()}'
        ))

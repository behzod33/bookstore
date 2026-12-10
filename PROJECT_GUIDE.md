# BookStore — техническое руководство

Краткое описание проекта — в [README.md](README.md).

BookStore — учебный проект на Django: книжный магазин с HTML-каталогом и REST API.

## Возможности

- **Каталог книг** (HTML): список с поиском по названию, автору и жанру, страница книги с биографией автора.
- **Покупки** для зарегистрированных клиентов: регистрация и вход на сайте, корзина, оформление заказа
  и история заказов.
- **Кошелёк**: при регистрации на него начисляется приветственный бонус 500 смн., покупки оплачиваются
  с него. Перед оплатой проверяется баланс и остаток книг на складе. Пополнить баланс может
  администратор в админ-панели («Wallets»), каждое изменение попадает в историю операций.
- **REST API** с документацией Swagger:
  - книги и авторы (читать могут все, изменять — только администраторы);
  - регистрация и профиль пользователя, вход по JWT;
  - корзина, покупка из кошелька, отзывы с оценкой 1–5, древовидные комментарии к книгам.
- **Админ-панель Django** для управления всеми данными.

## Технологии

- Python 3.10+, Django 5.0, Django REST Framework, drf-yasg, djangorestframework-simplejwt
- SQLite по умолчанию, PostgreSQL — по желанию
- Bootstrap 5 для страниц каталога

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_books        # демо-книги с обложками, по желанию
python manage.py createsuperuser
python manage.py runserver
```

Откройте:

| Адрес | Что там |
| --- | --- |
| <http://127.0.0.1:8000/> | Каталог книг |
| <http://127.0.0.1:8000/account/sign-up/> | Регистрация (вход — `/account/login/`) |
| <http://127.0.0.1:8000/cart/> | Корзина и кнопка «Купить» |
| <http://127.0.0.1:8000/orders/> | Мои заказы |
| <http://127.0.0.1:8000/account/wallet/> | Кошелёк и история операций |
| <http://127.0.0.1:8000/swagger/> | Документация API |
| <http://127.0.0.1:8000/admin/> | Админ-панель |

Книги, авторов, жанры и т. д. удобнее всего добавлять через админ-панель.

### PostgreSQL

Задайте переменные окружения перед запуском — без них используется SQLite:

```bash
POSTGRES_DB=bookstore_db POSTGRES_USER=postgres POSTGRES_PASSWORD=... POSTGRES_HOST=localhost POSTGRES_PORT=5432
```

Также можно задать `DJANGO_SECRET_KEY` и `DJANGO_DEBUG=0` для боевого окружения.

## API

Авторизация: `POST /auth/sign-in/` возвращает `access`-токен, его передают в заголовке `Authorization: Bearer <token>`.

| Метод | Адрес | Описание |
| --- | --- | --- |
| POST | `/auth/sign-up/` | Регистрация (сразу возвращает токены) |
| POST | `/auth/sign-in/` | Получить JWT |
| POST | `/auth/token/refresh/`, `/auth/token/verify/` | Обновить / проверить токен |
| GET, PUT | `/auth/details/` | Профиль текущего пользователя |
| GET, POST | `/api/book/` | Книги (`?q=` — поиск) |
| GET, PUT, DELETE | `/api/book/<id>/` | Книга |
| GET, POST | `/api/book/authors/` | Авторы |
| GET, PUT, PATCH, DELETE | `/api/book/authors/<id>/` | Автор |
| GET, POST | `/api/shop/` | Корзина / добавить книгу (`book`, `quantity`; повторное добавление увеличивает количество) |
| PATCH, DELETE | `/api/shop/<id>/` | Изменить количество / удалить позицию из корзины |
| GET, POST | `/api/order/` | Мои заказы / купить всё из корзины, оплатив из кошелька |
| GET | `/api/order/<id>/` | Заказ |
| GET | `/api/wallet/` | Баланс кошелька и история операций |
| GET, POST | `/api/review/` | Одобренные отзывы (`?book=<id>`) / оставить отзыв |
| PUT, DELETE | `/api/review/<id>/` | Изменить / удалить свой отзыв |
| GET, POST | `/api/comment/<book_id>/` | Дерево комментариев / новый комментарий (`parent` — ответ) |
| DELETE | `/api/comment/detail/<id>/` | Удалить свой комментарий вместе с ответами |

## Структура

- `BookStore/` — настройки и корневые URL
- `bookapp/` — книги, авторы, жанры, издательства, скидки; HTML-каталог
- `userapp/` — профиль пользователя, регистрация и вход, кошелёк
- `shoppingapp/` — корзина
- `orderapp/` — заказы и оплата (`services.checkout`)
- `reviewapp/` — отзывы
- `commentapp/` — комментарии
- `utils/` — общие права доступа
- `templates/` — базовый шаблон и статика

## Тесты

```bash
python manage.py test
```

from django.apps import AppConfig
from django.db.backends.signals import connection_created


def register_unicode_lower(sender, connection, **kwargs):
    # Встроенный LOWER в SQLite понимает только латиницу — заменяем на Python-версию,
    # чтобы поиск по кириллице не зависел от регистра.
    if connection.vendor == 'sqlite':
        connection.connection.create_function(
            'LOWER', 1, lambda value: value.lower() if isinstance(value, str) else value, deterministic=True
        )


class BookApp(AppConfig):
    name = "bookapp"

    def ready(self):
        connection_created.connect(register_unicode_lower)

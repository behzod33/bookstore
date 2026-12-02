from django.contrib import admin
from .models import Author, Book, Category, Discount, Genre, Inventory, Publisher


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'price', 'published_date')
    list_filter = ('genre', 'category')
    search_fields = ('title', 'author__name')


admin.site.register([Author, Category, Discount, Genre, Inventory, Publisher])

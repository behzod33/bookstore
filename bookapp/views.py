from django.db.models import Q
from django.db.models.functions import Lower
from django.shortcuts import get_object_or_404, render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from utils.permissions import IsAdminOrReadOnly
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer
import logging

logger = logging.getLogger('bookapp.views')


def filter_books(query):
    books = Book.objects.select_related('author', 'genre', 'discount')
    if query:
        query = query.lower()
        books = books.alias(
            title_lower=Lower('title'), author_lower=Lower('author__name'), genre_lower=Lower('genre__name')
        ).filter(
            Q(title_lower__contains=query) | Q(author_lower__contains=query) | Q(genre_lower__contains=query)
        )
    return books


# --- HTML-страницы ---

def book_list(request):
    query = request.GET.get('q', '').strip()
    return render(request, 'bookapp/book_list.html', {'books': filter_books(query), 'query': query})


def book_detail(request, book_id):
    book = get_object_or_404(
        Book.objects.select_related('author', 'publisher', 'genre', 'category', 'inventory'), pk=book_id
    )
    return render(request, 'bookapp/book_detail.html', {'book': book})


# --- REST API ---

class BookView(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        books = filter_books(request.query_params.get('q', '').strip())
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookDetailView(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request, book_id):
        book = get_object_or_404(Book, pk=book_id)
        return Response(BookSerializer(book).data)

    def put(self, request, book_id):
        book = get_object_or_404(Book, pk=book_id)
        serializer = BookSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, book_id):
        book = get_object_or_404(Book, pk=book_id)
        book.delete()
        return Response({"message": "book has been successfully removed."}, status=status.HTTP_200_OK)


class AuthorView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]


class AuthorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_url_kwarg = 'author_id'

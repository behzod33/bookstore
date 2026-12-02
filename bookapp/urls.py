from django.urls import path
from . import views

urlpatterns = [
    path('', views.BookView.as_view(), name='book-view'),
    path('<int:book_id>/', views.BookDetailView.as_view(), name='book-detail-view'),
    path('authors/', views.AuthorView.as_view(), name='author-view'),
    path('authors/<int:author_id>/', views.AuthorDetailView.as_view(), name='author-detail-view'),
]

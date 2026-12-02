from django.urls import path
from . import views

urlpatterns = [
    path('<int:book_id>/', views.CommentList.as_view(), name='comment'),
    path('detail/<int:comment_id>/', views.CommentDetail.as_view(), name='comment_detail'),
]

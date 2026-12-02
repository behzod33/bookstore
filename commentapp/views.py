from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from bookapp.models import Book
from .models import Comment
from .serializers import CommentSerializer
import logging

logger = logging.getLogger('commentapp.views')


class CommentList(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, book_id):
        book = get_object_or_404(Book, id=book_id)
        main_comments = Comment.objects.filter(book=book, parent__isnull=True)
        return Response(CommentSerializer(main_comments, many=True).data, status=status.HTTP_200_OK)

    def post(self, request, book_id):
        book = get_object_or_404(Book, id=book_id)
        serializer = CommentSerializer(data=request.data, context={'book_id': book.id})
        if serializer.is_valid():
            serializer.save(user=request.user, book=book)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CommentDetail(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, comment_id):
        comment = get_object_or_404(Comment, id=comment_id, user=request.user)
        logger.info(f"Deleting comment with ID {comment_id}.")
        # Ответы удаляются каскадно вместе с родительским комментарием
        comment.delete()
        return Response(True, status=status.HTTP_200_OK)

from rest_framework import serializers
from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'user', 'book', 'parent', 'comment_text', 'created_at', 'replies']
        read_only_fields = ['book']

    def get_replies(self, comment):
        # Дерево комментариев: ответы сериализуются рекурсивно
        return CommentSerializer(comment.replies.all(), many=True).data

    def validate_parent(self, parent):
        book_id = self.context.get('book_id')
        if parent and book_id and parent.book_id != book_id:
            raise serializers.ValidationError("Parent comment belongs to another book.")
        return parent

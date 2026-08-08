from rest_framework import serializers
from django.contrib.auth import get_user_model
from taggit.serializers import TagListSerializerField, TaggitSerializer
from .. models import Post, Comment, Image, Video, Notification, ContactMessage

User = get_user_model()


class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


# 1. Image Serializer
class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Image
        fields = ['id', 'post', 'image_file', 'title', 'Description', 'created']


# 2. Video Serializer
class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ['id', 'post', 'video_file', 'title', 'created']


# 3. Comment Serializer
class CommentSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'post', 'user', 'body', 'created', 'updated']
        read_only_fields = ['post', 'user']


# 4. Post Serializers
class PostSerializer(serializers.ModelSerializer):
    auther = UserSimpleSerializer(read_only=True)
    images = ImageSerializer(many=True, read_only=True)
    videos = VideoSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    likes_count = serializers.IntegerField(source='likes.count', read_only=True)
    tags = TagListSerializerField()

    class Meta:
        model = Post
        fields = [
            'id', 'auther', 'Description', 'created', 'updated',
            'tags', 'likes_count', 'total_likes', 'images', 'videos', 'comments'
        ]


class PostCreateUpdateSerializer(TaggitSerializer, serializers.ModelSerializer):
    tags = TagListSerializerField(required=True)

    class Meta:
        model = Post
        fields = ['Description', 'tags']


# 5. Notification Serializer
class NotificationSerializer(serializers.ModelSerializer):
    sender = UserSimpleSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'sender', 'receiver', 'post', 'type', 'comment_excerpt', 'is_read', 'created']


# 6. Contact Message Serializer
class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ['id', 'full_name', 'email', 'phone', 'company', 'message', 'created_at']
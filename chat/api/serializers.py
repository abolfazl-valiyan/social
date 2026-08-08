from rest_framework import serializers
from django.contrib.auth import get_user_model
from chat.models import ChatRoom, Message

User = get_user_model()


class ChatUserSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'avatar']

    def get_avatar(self, obj):
        # اگر در مدل یوزر فیلد photo داری
        if hasattr(obj, 'photo') and obj.photo:
            return obj.photo.url
        return None


class MessageSerializer(serializers.ModelSerializer):
    sender_detail = ChatUserSerializer(source='sender', read_only=True)
    created_at_formatted = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'room', 'sender', 'sender_detail', 'text', 'is_read', 'is_deleted', 'created_at', 'created_at_formatted']
        read_only_fields = ['id', 'room', 'sender', 'is_read', 'is_deleted', 'created_at']

    def get_created_at_formatted(self, obj):
        from django.utils import timezone
        local_time = timezone.localtime(obj.created_at)
        return local_time.strftime("%H:%M")


class ChatRoomSerializer(serializers.ModelSerializer):
    opponent = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = ['id', 'opponent', 'last_message', 'unread_count', 'created_at']

    def get_opponent(self, obj):
        request = self.context.get('request')
        if not request:
            return None
        # پیدا کردن کاربری که خود ما نیستیم
        opponent_user = obj.user2 if obj.user1 == request.user else obj.user1
        return ChatUserSerializer(opponent_user).data

    def get_last_message(self, obj):
        # دریافت آخرین پیامی که حذف نشده است
        last_msg = obj.messages.filter(is_deleted=False).last()
        if last_msg:
            return MessageSerializer(last_msg).data
        return None

    def get_unread_count(self, obj):
        request = self.context.get('request')
        if not request:
            return 0
        # تعداد پیام‌های خوانده‌نشده از طرف مقابل
        return obj.messages.filter(is_deleted=False, is_read=False).exclude(sender=request.user).count()
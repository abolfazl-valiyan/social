from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.contrib.auth import get_user_model

from chat.models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer

User = get_user_model()


# ==========================================
# 1. CHAT ROOM CRUD
# ==========================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def chat_inbox_api(request):
    user = request.user
    rooms = ChatRoom.objects.filter(Q(user1=user) | Q(user2=user)).order_by('-created_at')
    serializer = ChatRoomSerializer(rooms, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_chat_api(request, username):
    current_user = request.user
    target_user = get_object_or_404(User, username=username)

    if current_user == target_user:
        return Response({"detail": "You cannot start a chat with yourself."}, status=status.HTTP_400_BAD_REQUEST)

    # بررسی وجود روم از قبل
    room = ChatRoom.objects.filter(
        (Q(user1=current_user) & Q(user2=target_user)) |
        (Q(user1=target_user) & Q(user2=current_user))
    ).first()

    if not room:
        room = ChatRoom.objects.create(user1=current_user, user2=target_user)

    serializer = ChatRoomSerializer(room, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET', 'DELETE'])
@permission_classes([IsAuthenticated])
def chat_room_detail_api(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)

    # امنیت: فقط اعضای روم دسترسی دارند
    if request.user != room.user1 and request.user != room.user2:
        return Response({"detail": "UnAuthorized."}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        serializer = ChatRoomSerializer(room, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'DELETE':
        room.delete()
        return Response({"detail": "Chat room deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# ==========================================
# 2. MESSAGE CRUD
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def room_messages_api(request, room_id):

    room = get_object_or_404(ChatRoom, id=room_id)

    if request.user != room.user1 and request.user != room.user2:
        return Response({"detail": "UnAuthorized."}, status=status.HTTP_403_FORBIDDEN)

    # --- GET: لیست پیام‌ها ---
    if request.method == 'GET':
        messages = room.messages.filter(is_deleted=False).order_by('created_at')

        # وقتی کاربر پیام‌ها را باز می‌کند، پیام‌های طرف مقابل خوانده‌شده (Seen) می‌شوند
        room.messages.filter(is_deleted=False, is_read=False).exclude(sender=request.user).update(is_read=True)

        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # --- POST: ارسال پیام ---
    elif request.method == 'POST':
        text = request.data.get('text')
        if not text:
            return Response({"detail": "Text is required."}, status=status.HTTP_400_BAD_REQUEST)

        message = Message.objects.create(room=room, sender=request.user, text=text)
        serializer = MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def message_detail_api(request, message_id):
    message = get_object_or_404(Message, id=message_id)

    # فقط فرستنده پیام حق ویرایش یا حذف دارد
    if message.sender != request.user:
        return Response({"detail": "UnAuthorized. Only the sender can modify this message."},
                        status=status.HTTP_403_FORBIDDEN)

    # --- PATCH: ویرایش متن پیام ---
    if request.method == 'PATCH':
        text = request.data.get('text')
        if not text:
            return Response({"detail": "Text is required."}, status=status.HTTP_400_BAD_REQUEST)

        message.text = text
        message.save()
        serializer = MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # --- DELETE: حذف پیام ---
    elif request.method == 'DELETE':
        message.is_deleted = True
        message.save()
        return Response({"detail": "Message deleted successfully.", "message_id": message.id},
                        status=status.HTTP_200_OK)
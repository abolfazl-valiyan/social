from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import ChatRoom, Message

User = get_user_model()


@login_required
def start_chat(request, username):
    current_user = request.user
    target_user = get_object_or_404(User, username=username)

    # Prevent users from starting a chat with themselves
    if current_user == target_user:
        return redirect('chat:chat_inbox')

    # Look for an existing room between these two users
    room = ChatRoom.objects.filter(
        (Q(user1=current_user) & Q(user2=target_user)) |
        (Q(user1=target_user) & Q(user2=current_user))
    ).first()

    # If no room exists, create a new one safely
    if not room:
        room = ChatRoom.objects.create(user1=current_user, user2=target_user)

    # Redirect to the live chat room
    return redirect('chat:room_detail', room_id=room.id)


@login_required
def chat_inbox(request):
    user = request.user
    # Fetch rooms where the current user is either user1 or user2
    rooms = ChatRoom.objects.filter(Q(user1=user) | Q(user2=user)).order_by('-created_at')

    context = {
        'rooms': rooms,
    }
    return render(request, 'inbox.html', context)


@login_required
def chat_room_detail(request, room_id):
    user = request.user
    # Get the room or return 404 if it doesn't exist
    room = get_object_or_404(ChatRoom, id=room_id)

    # Security check: Ensure the logged-in user belongs to this room
    if room.user1 != user and room.user2 != user:
        return redirect('chat:chat_inbox')

    # Fetch all rooms for the current user
    rooms = ChatRoom.objects.filter(Q(user1=user) | Q(user2=user)).order_by('-created_at')

    # Fetch the history of messages for this room
    messages = room.messages.all()

    # Identify the other participant in the chat
    opponent = room.user2 if room.user1 == user else room.user1

    context = {
        'room': room,
        'rooms': rooms,
        'messages': messages,
        'opponent': opponent,
        'active_room_id': room_id,
    }
    return render(request, 'inbox.html', context)


@login_required
def get_room_messages(request, room_id):
    try:
        room = ChatRoom.objects.get(id=room_id)
        if request.user != room.user1 and request.user != room.user2:
            return JsonResponse({'error': 'غیرمجاز'}, status=403)

        # 👈 فقط پیام‌هایی که حذف نشده‌اند را بگیر
        messages = room.messages.filter(is_deleted=False)

        messages_data = []
        for msg in messages:
            avatar_url = msg.sender.photo.url if msg.sender.photo else None
            local_time = timezone.localtime(msg.created_at)
            messages_data.append({
                'id': msg.id,
                'sender': msg.sender.username,
                'text': msg.text,
                'avatar': avatar_url,
                'created_at': local_time.strftime("%H:%M")
            })
        return JsonResponse({'messages': messages_data})
    except ChatRoom.DoesNotExist:
        return JsonResponse({'error': 'اتاق یافت نشد'}, status=404)

@login_required
def delete_message(request, message_id):
    if request.method == 'POST':
        message = get_object_or_404(Message, id=message_id)
        # فقط فرستنده پیام اجازه حذف دارد
        if message.sender == request.user:
            message.is_deleted = True
            message.save()
            return JsonResponse({'status': 'success', 'message_id': message_id})
        return JsonResponse({'status': 'error', 'message': 'UnAuthorized'}, status=403)
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def delete_chat(request, room_id):
    if request.method == 'POST':
        room = get_object_or_404(ChatRoom, id=room_id)
        # بررسی اینکه کاربر عضو این اتاق هست یا نه
        if request.user == room.user1 or request.user == room.user2:
            room.delete() # یا می‌توانی ر room.is_active = False کنی
            return JsonResponse({'status': 'success', 'room_id': room_id})
        return JsonResponse({'status': 'error', 'message': 'UnAuthorized'}, status=403)
    return JsonResponse({'status': 'error'}, status=400)

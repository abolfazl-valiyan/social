import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import ChatRoom, Message
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        self.user = self.scope['user']

        # بررسی اگر کاربر احراز هویت شده باشد
        if self.user.is_authenticated:
            # کاربر را به گروه اتاق اضافه کن
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()
        else:
            # اتصال را رد کن
            await self.close()

    async def disconnect(self, close_code):
        # کاربر را از گروه اتاق حذف کن
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # دریافت پیام از WebSocket (Frontend)
    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action', 'send_message')

        # حالت اول: درخواست حذف پیام
        if action == 'delete_message':
            message_id = data.get('message_id')
            if message_id:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message_delete',
                        'message_id': message_id
                    }
                )

        # حالت دوم: ارسال پیام جدید
        else:
            message_text = data.get('message', '').strip()
            if message_text:
                # پیام را ذخیره کرده و شیء ساخت‌شده را می‌گیریم تا id آن را داشته باشیم
                message_obj = await self.save_message(self.room_id, self.user, message_text)

                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message_id': message_obj.id,  # ارسال ID پیام به گروه
                        'message': message_text,
                        'sender_username': self.user.username,
                        'sender_name': self.user.get_full_name() or self.user.username
                    }
                )

    # دریافت پیام از گروه اتاق
    # دریافت پیام از گروه اتاق
    async def chat_message(self, event):
        # اطلاعات فرستنده را بگیر
        sender = await self.get_sender(event['sender_username'])
        sender_avatar = sender.get('avatar', '/static/images/images.png')
        current_time = timezone.now()
        local_time = timezone.localtime(current_time)
        time_str = local_time.strftime("%H:%M")

        # پیام را به WebSocket ارسال کن
        await self.send(text_data=json.dumps({
            'message_id': event['message_id'],  # 👈 این خط جا افتاده بود!
            'message': event['message'],
            'sender': event['sender_username'],
            'avatar': sender_avatar,
            'timestamp': time_str
        }, ensure_ascii=False))

    @database_sync_to_async
    def get_sender(self, username):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = User.objects.get(username=username)
        # استفاده از فیلد photo در مدل User
        avatar_url = user.photo.url if user.photo else '/static/images/images.png'
        return {'avatar': avatar_url}

    @database_sync_to_async
    def save_message(self, room_id, user, text):
        room = ChatRoom.objects.get(id=room_id)
        return Message.objects.create(room=room, sender=user, text=text)

    # متد جدید برای هماهنگ‌سازی حذف پیام در فرانت‌ند
    async def chat_message_delete(self, event):
        await self.send(text_data=json.dumps({
            'action': 'delete_message',
            'message_id': event['message_id']
        }))


class PresenceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.group_name = "presence_status"

        if self.user.is_authenticated:
            # ۱. عضویت در گروه وضعیت‌ها
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()

            # ۲. آنلاین کردن کاربر در دیتابیس
            await self.update_user_status(True)

            # ۳. ارسال سیگنال آنلاین شدن به بقیه کاربران
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "user_status_change",
                    "username": self.user.username,
                    "is_online": True
                }
            )
        else:
            await self.close()

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            # ۱. آفلاین کردن کاربر در دیتابیس
            await self.update_user_status(False)

            # ۲. ارسال سیگنال آفلاین شدن به بقیه کاربران
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "user_status_change",
                    "username": self.user.username,
                    "is_online": False
                }
            )
            # ۳. خروج از گروه وضعیت‌ها
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # متدی که پیام تغییر وضعیت را به فرانت‌اند ارسال می‌کند
    async def user_status_change(self, event):
        await self.send(text_data=json.dumps({
            "username": event["username"],
            "is_online": event["is_online"]
        }))

    # آپدیت وضعیت در دیتابیس به صورت آسنکرون
    @database_sync_to_async
    def update_user_status(self, status):
        User.objects.filter(pk=self.user.pk).update(is_online=status)

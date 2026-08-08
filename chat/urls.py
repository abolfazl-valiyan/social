from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('inbox/', views.chat_inbox, name='chat_inbox'),
    path('room/<int:room_id>/', views.chat_room_detail, name='room_detail'),
    path('start/<str:username>/', views.start_chat, name='start_chat'),
    path('fetch-messages/<int:room_id>/', views.get_room_messages, name='get_room_messages'),
    path('delete_message/<int:message_id>/', views.delete_message, name='delete_message'),
    # اگر delete_chat هم همین مشکل را داشت، آن را هم مثل زیر تنظیم کن:
    path('delete_chat/<int:room_id>/', views.delete_chat, name='delete_chat'),
]

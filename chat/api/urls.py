from django.urls import path
from .views import (
    chat_inbox_api,
    start_chat_api,
    chat_room_detail_api,
    room_messages_api,
    message_detail_api
)

app_name = 'chat_api'

urlpatterns = [
    # Rooms
    path('inbox/', chat_inbox_api, name='api_chat_inbox'),
    path('start/<str:username>/', start_chat_api, name='api_start_chat'),
    path('rooms/<int:room_id>/', chat_room_detail_api, name='api_chat_room_detail'),

    # Messages
    path('rooms/<int:room_id>/messages/', room_messages_api, name='api_room_messages'),
    path('messages/<int:message_id>/', message_detail_api, name='api_message_detail'),
]
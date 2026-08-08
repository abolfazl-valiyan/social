from django.urls import path
from .viwes import *

app_name = 'social_api'

urlpatterns = [
    # Posts
    path('posts/', post_list_create_api, name='api_post_list_create'),
    path('posts/<int:pk>/', post_detail_api, name='api_post_detail'),
    path('posts/<int:pk>/like/', toggle_like_post_api, name='api_post_like'),
    path('posts/<int:pk>/save/', toggle_save_post_api, name='api_post_save'),

    # Comments
    path('posts/<int:post_id>/comments/', post_comments_api, name='api_post_comments'),
    path('comments/<int:pk>/', comment_detail_api, name='api_comment_detail'),

    # Images CRUD
    path('images/', image_list_create_api, name='api_image_list_create'),
    path('images/<int:pk>/', image_detail_api, name='api_image_detail'),

    # Videos CRUD
    path('videos/', video_list_create_api, name='api_video_list_create'),
    path('videos/<int:pk>/', video_detail_api, name='api_video_detail'),
    # Notifications
    path('notifications/', notification_list_api, name='api_notifications'),
    path('notifications/<int:pk>/read/', mark_notification_read_api, name='api_mark_notification_read'),

    # Contact Messages
    path('contact/', contact_message_list_create_api, name='api_contact_list_create'),
    path('contact/<int:pk>/', contact_message_detail_api, name='api_contact_detail_actions'),
]

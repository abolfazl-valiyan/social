from django.urls import path
from django.contrib.auth import views as auth_views, authenticate
from . import views

app_name = 'social'
urlpatterns = [
    path('', views.post_list, name='home'),
    path('profile/<str:username>/', views.profile, name='profile'),

    # path('posts/', views.post_lists, name='posts'),
    path('posts/detail/<pk>/', views.post_detail, name='post_detail'),
    path('posts/post/<str:tag_slug>', views.post_list, name='posts_by_tag'),
    path('posts/create_post/', views.post_create, name='post_create'),
    path('posts/delete-post/<pk>', views.delete_post, name='delete_post'),
    path('posts/edit-post/<pk>', views.edit_post, name='edit_post'),
    path('posts/delete-image/<pk>', views.delete_image, name='delete_image'),
    path('search/', views.search, name='search'),
    path('posts/<pk>/comments/', views.post_comments, name='post_comments'),
    path('edit-post/', views.edit_post, name='edit_post'),
    path('like_post/', views.like_post, name='like_post'),
    path('save-post/', views.save_post, name='save_post'),
    path('profile/<str:username>/saved/', views.show_saved_posts, name='show_saved'),
    path('users/', views.show_users, name='users'),
    path('users/<username>', views.show_detail_users, name='detail_user'),
    path('follow/', views.user_follow, name='user_follow'),
    path('profile/<str:username>/about/', views.profile_about, name='profile_about'),
    path('profile/<str:username>/followers/', views.followers_list, name='followers_list'),
    path('profile/<str:username>/followings/', views.following_list, name='following_list'),
    path('profile/<str:username>/edit/', views.edit_user, name='edit_user'),
    path('upload-images/', views.upload_profile_images, name='upload_images'),
    path('notifications/', views.notifications_list, name='notifications_list'),
    path('notifications/mark-read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('trending-tags/', views.trending_tags_list, name='trending_tags_list'),
    path('analysis/', views.user_analytics, name='analysis'),
    path('contact/', views.contact_view, name='contact'),
]

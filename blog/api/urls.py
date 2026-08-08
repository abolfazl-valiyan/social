from django.urls import path
from . import  views

app_name = 'blog_api'

urlpatterns = [
    # C & R (List & Create)
    path('posts/', views.post_list_create_api_view, name='api_post_list_create'),

    # R & U & D (Detail, Update & Delete)
    path('posts/<int:id>/', views.post_detail_api_view, name='api_post_detail_actions'),

    # Categories
    path('categories/', views.category_list_create_api_view, name='api_category_list_create'),
    path('categories/<int:id>/', views.category_detail_api_view, name='api_category_detail_actions'),
]
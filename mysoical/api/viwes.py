from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

from .. models import Post, Comment, Image, Video, Notification, ContactMessage
from .serializers import (
    PostSerializer, PostCreateUpdateSerializer,
    CommentSerializer, ImageSerializer, VideoSerializer,
    NotificationSerializer, ContactMessageSerializer
)


class StandardResultsPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


# ==========================================
# 1. POST CRUD & ACTIONS
# ==========================================

@api_view(['GET', 'POST'])
def post_list_create_api(request):
    if request.method == 'GET':
        posts = Post.objects.all()

        # Filter by Tag
        tag_slug = request.GET.get('tag')
        if tag_slug:
            posts = posts.filter(tags__slug__in=[tag_slug])

        paginator = StandardResultsPagination()
        paginated_posts = paginator.paginate_queryset(posts, request)
        serializer = PostSerializer(paginated_posts, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"detail": "Unauthenticated."}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = PostCreateUpdateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(auther=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def post_detail_api(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.method == 'GET':
        serializer = PostSerializer(post)
        return Response(serializer.data)

    if not request.user.is_authenticated:
        return Response({"detail": "Unauthenticated."}, status=status.HTTP_401_UNAUTHORIZED)

    if post.auther != request.user and not request.user.is_staff:
        return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = PostCreateUpdateSerializer(post, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        post.delete()
        return Response({"detail": "Post deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like_post_api(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    if user in post.likes.all():
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True
        if post.auther != user:
            Notification.objects.create(sender=user, receiver=post.auther, post=post, type='like')

    post.total_likes = post.likes.count()
    post.save()
    return Response({"liked": liked, "total_likes": post.total_likes}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_save_post_api(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    if user in post.saved_by.all():
        post.saved_by.remove(user)
        saved = False
    else:
        post.saved_by.add(user)
        saved = True
    return Response({"saved": saved}, status=status.HTTP_200_OK)


# ==========================================
# 2. COMMENT CRUD
# ==========================================

@api_view(['GET', 'POST'])
def post_comments_api(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if request.method == 'GET':
        comments = post.comments.all()
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"detail": "Unauthenticated."}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            comment = serializer.save(post=post, user=request.user)
            if post.auther != request.user:
                Notification.objects.create(
                    sender=request.user,
                    receiver=post.auther,
                    post=post,
                    type='comment',
                    comment_excerpt=comment.body[:30]
                )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def comment_detail_api(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if comment.user != request.user and not request.user.is_staff:
        return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = CommentSerializer(comment, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        comment.delete()
        return Response({"detail": "Comment deleted."}, status=status.HTTP_204_NO_CONTENT)


# ==========================================
# 1. IMAGE CRUD
# ==========================================

# GET List & POST (ایجاد و دریافت لیست تصاویر یک پست)
@api_view(['GET', 'POST'])
def image_list_create_api(request):
    if request.method == 'GET':
        post_id = request.GET.get('post_id')
        if post_id:
            images = Image.objects.filter(post_id=post_id)
        else:
            images = Image.objects.all()
        serializer = ImageSerializer(images, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication credentials were not provided."},
                            status=status.HTTP_401_UNAUTHORIZED)

        serializer = ImageSerializer(data=request.data)
        if serializer.is_valid():
            post = serializer.validated_data['post']
            if post.auther != request.user and not request.user.is_staff:
                return Response({"detail": "You do not have permission to add images to this post."},
                                status=status.HTTP_403_FORBIDDEN)

            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# GET Detail, PUT/PATCH & DELETE (دریافت جزئیات، ویرایش و حذف تصویر)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def image_detail_api(request, pk):
    image = get_object_or_404(Image, pk=pk)

    # مشاهده جزئیات تصویر
    if request.method == 'GET':
        serializer = ImageSerializer(image)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # بررسی دسترسی مالک برای ویرایش و حذف
    if not request.user.is_authenticated:
        return Response({"detail": "Authentication credentials were not provided."},
                        status=status.HTTP_401_UNAUTHORIZED)

    if image.post.auther != request.user and not request.user.is_staff:
        return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

    # ویرایش (عنوان، توضیحات یا خود عکس)
    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = ImageSerializer(image, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # حذف تصویر
    elif request.method == 'DELETE':
        image.delete()
        return Response({"detail": "Image deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# ==========================================
# 2. VIDEO CRUD
# ==========================================

# GET List & POST (ایجاد و دریافت لیست ویدیوها)
@api_view(['GET', 'POST'])
def video_list_create_api(request):
    if request.method == 'GET':
        post_id = request.GET.get('post_id')
        if post_id:
            videos = Video.objects.filter(post_id=post_id)
        else:
            videos = Video.objects.all()
        serializer = VideoSerializer(videos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication credentials were not provided."},
                            status=status.HTTP_401_UNAUTHORIZED)

        serializer = VideoSerializer(data=request.data)
        if serializer.is_valid():
            post = serializer.validated_data['post']
            if post.auther != request.user and not request.user.is_staff:
                return Response({"detail": "You do not have permission to add videos to this post."},
                                status=status.HTTP_403_FORBIDDEN)

            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# GET Detail, PUT/PATCH & DELETE (دریافت جزئیات، ویرایش و حذف ویدیو)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def video_detail_api(request, pk):
    video = get_object_or_404(Video, pk=pk)

    # مشاهده جزئیات ویدیو
    if request.method == 'GET':
        serializer = VideoSerializer(video)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # بررسی دسترسی مالک
    if not request.user.is_authenticated:
        return Response({"detail": "Authentication credentials were not provided."},
                        status=status.HTTP_401_UNAUTHORIZED)

    if video.post.auther != request.user and not request.user.is_staff:
        return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

    # ویرایش (عنوان یا فایل ویدیو)
    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = VideoSerializer(video, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # حذف ویدیو
    elif request.method == 'DELETE':
        video.delete()
        return Response({"detail": "Video deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

# ==========================================
# 4. NOTIFICATIONS CRUD
# ==========================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def notification_list_api(request):
    notifications = request.user.notifications.all()
    serializer = NotificationSerializer(notifications, many=True)
    return Response(serializer.data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def mark_notification_read_api(request, pk):
    notification = get_object_or_404(Notification, pk=pk, receiver=request.user)
    notification.is_read = True
    notification.save()
    return Response({"detail": "Marked as read."})


# ==========================================
# CONTACT MESSAGE CRUD
# ==========================================

# 1. List (فقط ادمین) & Create (همه کاربران، حتی مهمان)
@api_view(['GET', 'POST'])
def contact_message_list_create_api(request):
    # --- GET: دریافت لیست تمام پیام‌ها (فقط ادمین) ---
    if request.method == 'GET':
        if not (request.user.is_authenticated and request.user.is_staff):
            return Response(
                {"detail": "You do not have permission to view contact messages. Admin required."},
                status=status.HTTP_403_FORBIDDEN
            )
        messages = ContactMessage.objects.all()
        serializer = ContactMessageSerializer(messages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # --- POST: ارسال پیام جدید (برای همه آزاد است) ---
    elif request.method == 'POST':
        serializer = ContactMessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 2. Detail, Update & Delete (فقط ادمین)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def contact_message_detail_api(request, pk):
    # تمام عملیات‌های این ویو فقط برای ادمین مجاز است
    if not (request.user.is_authenticated and request.user.is_staff):
        return Response(
            {"detail": "You do not have permission to perform this action. Admin required."},
            status=status.HTTP_403_FORBIDDEN
        )

    contact_message = get_object_or_404(ContactMessage, pk=pk)

    # --- GET: مشاهده جزئیات یک پیام مشخص ---
    if request.method == 'GET':
        serializer = ContactMessageSerializer(contact_message)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # --- PUT & PATCH: ویرایش پیام ---
    elif request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = ContactMessageSerializer(contact_message, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # --- DELETE: حذف پیام ---
    elif request.method == 'DELETE':
        contact_message.delete()
        return Response(
            {"detail": "Contact message deleted successfully."},
            status=status.HTTP_204_NO_CONTENT
        )
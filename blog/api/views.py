from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

from blog.models import Post, Category
from .serializers import (
    PostListSerializer,
    PostDetailSerializer,
    PostCreateUpdateSerializer,
    CategorySerializer
)


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


# 1. READ ALL & CREATE (GET / POST)
@api_view(['GET', 'POST'])
def post_list_create_api_view(request):
    # --- GET: دریافت لیست پست‌ها ---
    if request.method == 'GET':
        posts = Post.published.all()

        search_query = request.GET.get('search', '')
        category_id = request.GET.get('category', '')
        sort_by = request.GET.get('sort', '')

        if search_query:
            posts = posts.filter(title__icontains=search_query)

        if category_id:
            posts = posts.filter(category_id=category_id)

        if sort_by == 'title_asc':
            posts = posts.order_by('title')
        elif sort_by == 'title_desc':
            posts = posts.order_by('-title')
        elif sort_by == 'date_desc':
            posts = posts.order_by('-published_date')
        elif sort_by == 'date_asc':
            posts = posts.order_by('published_date')

        paginator = StandardResultsSetPagination()
        paginated_posts = paginator.paginate_queryset(posts, request)
        serializer = PostListSerializer(paginated_posts, many=True)

        return paginator.get_paginated_response(serializer.data)

    # --- POST: ساخت پست جدید (نیازمند لاگین) ---
    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response(
                {"detail": "Authentication credentials were not provided."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        serializer = PostCreateUpdateSerializer(data=request.data)
        if serializer.is_valid():
            # نویسنده به‌صورت خودکار کاربری قرار می‌گیرد که درخواست داده است
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 2. READ SINGLE, UPDATE & DELETE (GET / PUT / PATCH / DELETE)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def post_detail_api_view(request, id):
    post = get_object_or_404(Post, id=id)

    # --- GET: مشاهده جزئیات پست ---
    if request.method == 'GET':
        serializer = PostDetailSerializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # چک کردن مالکیت پست برای ویرایش و حذف
    if not request.user.is_authenticated:
        return Response(
            {"detail": "Authentication credentials were not provided."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if post.author != request.user and not request.user.is_staff:
        return Response(
            {"detail": "You do not have permission to perform this action."},
            status=status.HTTP_403_FORBIDDEN
        )

    # --- PUT & PATCH: ویرایش پست ---
    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = PostCreateUpdateSerializer(post, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # --- DELETE: حذف پست ---
    elif request.method == 'DELETE':
        post.delete()
        return Response(
            {"detail": "Post deleted successfully."},
            status=status.HTTP_204_NO_CONTENT
        )


# 3. CATEGORIES LIST
# 1. CATEGORY: READ ALL & CREATE (GET / POST)
@api_view(['GET', 'POST'])
def category_list_create_api_view(request):
    # --- GET: دریافت لیست تمام دسته‌بندی‌ها ---
    if request.method == 'GET':
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # --- POST: ساخت دسته‌بندی جدید (فقط ادمین) ---
    elif request.method == 'POST':
        if not (request.user.is_authenticated and request.user.is_staff):
            return Response(
                {"detail": "You do not have permission to perform this action. Admin required."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 2. CATEGORY: READ SINGLE, UPDATE & DELETE (GET / PUT / PATCH / DELETE)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def category_detail_api_view(request, id):
    category = get_object_or_404(Category, id=id)

    # --- GET: مشاهده جزئیات یک دسته‌بندی ---
    if request.method == 'GET':
        serializer = CategorySerializer(category)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # چک کردن دسترسی ادمین برای ویرایش و حذف
    if not (request.user.is_authenticated and request.user.is_staff):
        return Response(
            {"detail": "You do not have permission to perform this action. Admin required."},
            status=status.HTTP_403_FORBIDDEN
        )

    # --- PUT & PATCH: ویرایش دسته‌بندی ---
    if request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = CategorySerializer(category, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # --- DELETE: حذف دسته‌بندی ---
    elif request.method == 'DELETE':
        category.delete()
        return Response(
            {"detail": "Category deleted successfully."},
            status=status.HTTP_204_NO_CONTENT
        )
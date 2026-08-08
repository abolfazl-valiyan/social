from django.shortcuts import render, get_object_or_404
from .models import Post,Category
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
def post_list(request):
    posts = Post.published.all()
    categories = Category.objects.all()

    # دریافت پارامترهای فیلتر و مرتب‌سازی از آدرس (URL)
    search_query = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    sort_by = request.GET.get('sort', '')

    # ۱. فیلتر جستجو
    if search_query:
        posts = posts.filter(title__icontains=search_query)

    # ۲. فیلتر دسته‌بندی
    if category_id:
        posts = posts.filter(category_id=category_id)

    # ۳. مرتب‌سازی
    if sort_by == 'title_asc':
        posts = posts.order_by('title')  # صعودی الف-ی
    elif sort_by == 'title_desc':
        posts = posts.order_by('-title')  # نزولی ی-الف
    elif sort_by == 'date_desc':
        posts = posts.order_by('-published_date')  # جدیدترین (نزولی)
    elif sort_by == 'date_asc':
        posts = posts.order_by('published_date')  # قدیمی‌ترین (صعودی)
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')

    try:
        posts_page = paginator.get_page(page_number)
    except PageNotAnInteger:
        posts_page = paginator.get_page(1)
    except EmptyPage:
        posts_page = paginator.get_page(paginator.num_pages)
    context = {
        'posts': posts_page,
        'categories': categories,
        'selected_category': category_id,
        'selected_sort': sort_by,
    }
    return render(request, 'blog/post_list.html', context)

# این ویو را هم بر اساس get_absolute_url که در مدل نوشتی اضافه می‌کنیم
def post_detail(request, id):
    post = get_object_or_404(Post, id=id, status=Post.Status.Published)
    context = {
        'post': post
    }
    return render(request, 'blog/post_detail.html', context)
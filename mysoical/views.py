from django.contrib.messages.context_processors import messages
from django.db.models import Count
from django.shortcuts import render, get_object_or_404, redirect, HttpResponse
from django.contrib.postgres.search import TrigramSimilarity
from django.db.models import F, Value
from django.db.models.functions import Coalesce
from django.views.generic import ListView
from .forms import *
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from .models import Image, Video,ContactMessage
from django.core.mail import send_mail
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from taggit.models import Tag
from django.contrib import messages
from accounts.models import User, Contact
from accounts.models import Contact
from .models import Notification
from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Count, Sum
import jdatetime


# def home(request):
#     return render(request,'social/home.html')
# def profile(request):
#     if request.user.is_authenticated:
#         user = User.objects.prefetch_related('followers','following').get(id=request.user.id)
#         posts = Post.objects.filter(auther=user)
#     else:
#         posts = []  # یا چیزی مشابه، مثل یک پیغام خطا
#     context = {
#         'posts': posts,
#     }
#     return render(request, 'social/profile.html', context)

def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts_queryset = (
        Post.objects
        .filter(auther=profile_user)
        .select_related('auther')
        .prefetch_related('comments', 'images', 'tags')
        .order_by('-created')
    )
    paginator = Paginator(posts_queryset, 3)
    page = request.GET.get("page")
    try:
        posts_page = paginator.page(page)
    except PageNotAnInteger:
        posts_page = paginator.page(1)
    except EmptyPage:
        posts_page = []

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/profile/profile_ajax.html', {
            'posts': posts_page,
            'is_me': request.user == profile_user  # فقط صفحه فعلی برای AJAX
        })
    post_errors = request.session.pop('post_form_errors', None)

    context = {
        'profile_user': profile_user,
        'is_me': request.user == profile_user,
        'posts': posts_page,
        'post_errors': post_errors,
        'paginator': paginator,
    }
    return render(request, 'social/profile/profile.html', context)


# def profile(request, username):
#     profile_user = get_object_or_404(User, username=username)
#
#     posts = (
#         Post.objects
#         .filter(auther=profile_user)
#         .select_related('auther')   # کاملاً درسته
#         .prefetch_related('comments', 'images', 'tags')
#         .order_by('-created')
#     )
#     paginator = Paginator(posts, 3)
#     page = request.GET.get("page")
#     try:
#         post = paginator.page(page)
#     except PageNotAnInteger:
#         post = paginator.page(1)
#     except EmptyPage:
#         post = []
#
#     if request.headers.get('x-requested-with') == 'XMLHttpRequest':
#         return render(request, 'social/profile_ajax.html', {
#             'posts': post
#         })
#     return render(request, 'social/profile.html', {
#         'profile_user': profile_user,
#         'posts': posts,
#     })


def ticket(request):
    if request.method == "POST":
        form = TitleForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            message = f"{cd['name']}\n {cd['email']}\n {cd['phone']}\n\n{cd['message']}"
            send_mail(cd['subject'], message, 'abolfazlvalian054@gmail.com', ['abolfazlvaliya@gmail.com'],
                      fail_silently=False)
            messages.success(request, 'Ticket sent')
    else:
        form = TitleForm()
    return render(request, "forms/ticket.html", {"form": form})


# def post_list(request,tag_slug=None):
#     post=Post.objects.all()
#     tag = None
#     if tag_slug:
#         tag = get_object_or_404(Tag, slug=tag_slug)
#         post = post.filter(tags__in=[tag])
#     context = {
#         'posts':post,
#         'tag':tag,
#     }
#     return  render(request,"social/list.html",context)
def post_list(request, tag_slug=None):
    queryset = (
        Post.objects.select_related("auther")
        .prefetch_related("tags", "comments", "images")
        .order_by("-total_likes")
    )
    tag = None
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        queryset = queryset.filter(tags__in=[tag])

    paginator = Paginator(queryset, 3)
    page = request.GET.get("page")

    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = []

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/list_ajax.html', {'posts': posts})
    context = {
        "posts": posts,
        "tag": tag,
    }
    return render(request, "social/home.html", context)


# def post_lists(request, tag_slug=None):
#     queryset = Post.objects.select_related("auther").order_by('-total_likes')
#
#     tag = None
#     if tag_slug:
#         tag = get_object_or_404(Tag, slug=tag_slug)
#         queryset = queryset.filter(tags__in=[tag])
#
#     paginator = Paginator(queryset, 3)
#     page = request.GET.get("page")
#
#     try:
#         posts = paginator.page(page)
#     except PageNotAnInteger:
#         posts = paginator.page(1)
#     except EmptyPage:
#         posts = []
#
#     if request.headers.get('x-requested-with') == 'XMLHttpRequest':
#         return render(request, 'social/list_ajax.html', {'posts': posts})
#     context = {
#         "posts": posts,
#         "tag": tag,
#     }
#     return render(request, "social/list.html", context)

def post_detail(request, pk):
    post = get_object_or_404(Post, id=pk)
    form = CommentForm()
    comments = post.comments.all()
    post_tags_ids = post.tags.values_list('id', flat=True)
    similar_posts = Post.objects.filter(tags__in=post_tags_ids).exclude(id=post.id)
    similar_posts = similar_posts.annotate(same_tags=Count('tags')).order_by('-same_tags', '-created')[:2]
    context = {
        'similar_posts': similar_posts,
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'social/detail.html', context)


# @login_required
# def post_create(request):
#     if request.method == "POST":
#         form = CreatePostForm(request.POST, request.FILES)
#         if form.is_valid():
#             post = form.save(commit=False)
#             post.auther = request.user
#             post.save()
#             form.save_m2m()
#
#             if 'image1' in request.FILES:
#                 Image.objects.create(image_file=request.FILES['image1'], post=post)
#             if 'image2' in request.FILES:
#                 Image.objects.create(image_file=request.FILES['image2'], post=post)
#             if 'image3' in request.FILES:
#                 Image.objects.create(image_file=request.FILES['image3'], post=post)
#
#             return redirect('social:profile')
#     else:
#         form = CreatePostForm()
#
#     return render(request, 'forms/create_post_form.html', {'form': form})
#
def post_create(request):
    if request.method == "POST":
        form = PostCreateForm(request.POST)
        images = request.FILES.getlist('images')
        video = request.FILES.get('video')

        if form.is_valid():
            post = Post.objects.create(
                auther=request.user,
                Description=form.cleaned_data['Description']
            )

            tag_data = form.cleaned_data['tags']
            tags_list = [tag.strip() for tag in tag_data.split(',') if tag.strip()]
            post.tags.add(*tags_list)

            # ذخیره عکس‌ها (حداکثر ۳ تا)
            for image in images[:3]:
                Image.objects.create(
                    image_file=image,
                    post=post
                )

            # ذخیره ویدیو
            if video:
                Video.objects.create(video_file=video, post=post)

            return redirect('social:profile', username=request.user.username)
        else:
            request.session['post_form_errors'] = form.errors
            return redirect('social:profile', username=request.user.username)

    return redirect('social:profile', username=request.user.username)


# def search(request):
#     query = None
#     result = []
#
#     if 'query' in request.GET:
#         form = SearchPost(data=request.GET)
#         if form.is_valid():
#             query = form.cleaned_data['query']
#
#             result1 = list(Post.objects.annotate(
#                 similarity=TrigramSimilarity('Description', query)
#             ).filter(similarity__gt=0.1).order_by('-similarity'))
#
#             result2 = list(Post.objects.annotate(
#                 tags_text=Coalesce(F('tags__name'), Value('')),
#                 similarity=TrigramSimilarity('tags_text', query)
#             ).filter(similarity__gt=0.1).order_by('-similarity'))
#
#             result = result1 + result2
#
#     context = {
#         'query': query,
#         'result': result
#     }
#     return render(request, 'social/search.html', context)


def search(request):
    query = None
    posts = []
    users = []

    if 'query' in request.GET:

        form = SearchPost(data=request.GET)

        if form.is_valid():
            query = form.cleaned_data['query']

            post_desc = list(
                Post.objects.annotate(
                    similarity=TrigramSimilarity(
                        'Description',
                        query
                    )
                ).filter(
                    similarity__gt=0.1
                ).order_by('-similarity')
            )

            post_tags = list(
                Post.objects.annotate(
                    tags_text=Coalesce(
                        F('tags__name'),
                        Value('')
                    ),
                    similarity=TrigramSimilarity(
                        'tags_text',
                        query
                    )
                ).filter(
                    similarity__gt=0.1
                ).order_by('-similarity')
            )

            posts = list(
                {post.id: post for post in post_desc + post_tags}.values()
            )

            users = User.objects.annotate(
                similarity=
                TrigramSimilarity('username', query) +
                TrigramSimilarity('first_name', query) +
                TrigramSimilarity('last_name', query)
            ).filter(
                similarity__gt=0.1
            ).order_by('-similarity')

    context = {
        'query': query,
        'posts': posts,
        'users': users,
    }

    return render(
        request,
        'social/search.html',
        context
    )


# @require_POST
# def post_comments(request, pk):
#     post = get_object_or_404(Post, id=pk)
#     comment = None
#     form = CommentForm(data=request.POST)
#     if form.is_valid():
#         comment = form.save(commit=False)
#         comment.post = post
#         comment.save()
#     context = {
#         'post': post,
#         'form': form,
#         'comment': comment,
#     }
#     return render(request, "forms/comment.html", context)
# def post_comments(request, pk):
#     post = get_object_or_404(Post, id=pk)
#     if request.method == 'POST':
#         body = request.POST.get('body', '').strip()
#         if body:
#             try:
#                 comment = Comment(
#                     post=post,
#                     user=request.user,
#                     body=body
#                 )
#                 comment.save()
#                 if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
#                     return JsonResponse({
#                         'status': 'success',
#                         'comment': {
#                             'user': request.user.get_full_name() or request.user.username,
#                             'body': body,
#                             'avatar': request.user.profile.photo.url if hasattr(request.user,
#                                                                                 'profile') and request.user.profile.photo else '/static/images/resources/comet-1.jpg'
#                         }
#                     })
#             except Exception as e:
#                 if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
#                     return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
#         else:
#             if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
#                 return JsonResponse({'status': 'error', 'message': 'Body is empty'}, status=400)
#     return redirect(post.get_absolute_url())

def post_comments(request, pk):
    post = get_object_or_404(Post, id=pk)
    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        if body:
            try:
                comment = Comment(
                    post=post,
                    user=request.user,
                    body=body
                )
                comment.save()
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    # واکشی آواتار مستقیماً از روی مدل کاربر (مطابق تمپلیت شما)
                    avatar_url = request.user.photo.url if request.user.photo else '/static/images/images.png'

                    return JsonResponse({
                        'status': 'success',
                        'comment': {
                            'user': request.user.get_full_name() or request.user.username,
                            'user_url': request.user.get_absolute_url(),  # 👈 اضافه شدن لینک پروفایل کامنت‌گذار
                            'body': body,
                            'avatar': avatar_url  # 👈 اصلاح مسیر عکس واقعی کاربر
                        }
                    })
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Body is empty'}, status=400)
    return redirect(post.get_absolute_url())


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Post, Image


@login_required
def edit_post(request, pk):
    # ۱. امنیت: فقط نویسنده پست بتونه ادیت کنه
    post = get_object_or_404(Post, id=pk, auther=request.user)

    if request.method == "POST":
        # گرفتن داده‌ها از فرم (اگر از Form استفاده نمی‌کنی، مستقیم از request.POST)
        description = request.POST.get('Description', '').strip()
        tags_data = request.POST.get('tags', '').strip()
        new_image = request.FILES.get('image1')

        if description:
            post.Description = description
            post.save()

            # ۲. مدیریت تگ‌ها (فارسی و انگلیسی)
            if tags_data:
                tags_list = [t.strip() for t in tags_data.split(',') if t.strip()]
                post.tags.set(tags_list)
            # ۳. مدیریت عکس (جایگزینی به جای ایجاد مجدد)
            if new_image:
                # اگر از قبل عکسی داشت، پاکش کن یا همون رو آپدیت کن
                img_obj = Image.objects.filter(post=post).first()
                if img_obj:
                    img_obj.image_file = new_image
                    img_obj.save()
                else:
                    Image.objects.create(image_file=new_image, post=post)

            return redirect('social:profile', username=request.user.username)

    # برای نمایش در صفحه ادیت
    # تبدیل تگ‌ها به یک رشته که با کاما جدا شده برای نمایش در اینپوت
    current_tags = ", ".join([tag.name for tag in post.tags.all()])

    context = {
        'post': post,
        'current_tags': current_tags,
    }
    return render(request, 'social/profile/edit_post.html', context)


@login_required
def delete_post(request, pk):
    if request.method == "POST":
        post = get_object_or_404(Post, id=pk)

        # بررسی مالکیت پست
        if post.auther != request.user:
            return JsonResponse({'status': 'error', 'message': 'دسترسی غیرمجاز'}, status=403)

        post.delete()
        return JsonResponse({'status': 'success', 'message': 'پست حذف شد'})

    return JsonResponse({'status': 'error', 'message': 'درخواست نامعتبر'}, status=400)


@login_required
def delete_image(request, pk):
    image = get_object_or_404(Image, id=pk)
    image.delete()
    return redirect('social:profile')


@login_required
@require_POST
def like_post(request):
    post_id = request.POST.get('post_id')
    if post_id is not None:
        post = get_object_or_404(Post, id=post_id)
        user = request.user
        if user in post.likes.all():
            post.likes.remove(user)
            liked = False
        else:
            post.likes.add(user)
            liked = True
        post_likes_count = post.likes.count()
        response_data = {
            'likes_count': post_likes_count,
            'liked': liked,
        }
    else:
        response_data = {'error': 'Post ID not found'}
    return JsonResponse(response_data)


@login_required
@require_POST
def save_post(request):
    post_id = request.POST.get('post_id')
    if post_id is not None:
        post = get_object_or_404(Post, id=post_id)
        user = request.user

        if user in post.saved_by.all():
            post.saved_by.remove(user)
            status = 'unsaved'
        else:
            post.saved_by.add(user)
            status = 'saved'

        return JsonResponse({'status': status})

    return JsonResponse({'error': 'Post ID not found'}, status=400)


@login_required
def show_saved_posts(request, username):
    profile_user = get_object_or_404(User, username=username)
    user = request.user
    saved_posts = user.saved_posts.all()
    paginator = Paginator(saved_posts, 3)
    page = request.GET.get('page', 1)
    try:
        saved_posts = paginator.page(page)
    except (PageNotAnInteger, EmptyPage):
        saved_posts = []
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/profile/save_posts_ajax.html', {'saved_posts': saved_posts})
    context = {
        'saved_posts': saved_posts,
        'profile_user': user,
        'is_me': request.user == profile_user,
    }
    return render(request, 'social/profile/show_save_posts.html', context)


@login_required
def show_users(request):
    users = User.objects.filter(is_active=True)
    return render(request, 'user/show_users.html', {'users': users})


@login_required
def show_detail_users(request, username):
    user = get_object_or_404(User, username=username, is_active=True)
    return render(request, 'user/show_detail_user.html', {'user': user})


# @login_required
# @require_POST
def user_follow(request):
    user_id = request.POST.get('id')  # گرفتن مقدار از POST
    if user_id:
        try:
            user = User.objects.get(id=user_id)

            if request.user == user:
                return JsonResponse({'error': 'Cannot follow yourself'})

            # بررسی اینکه آیا کاربر از قبل فالو کرده؟
            follow, created = Contact.objects.get_or_create(user_from=request.user, user_to=user)

            if not created:  # یعنی اگر از قبل فالو کرده بود، حذفش کن
                follow.delete()
                is_following = False
            else:
                is_following = True

            return JsonResponse({
                'follow': is_following,
                'followers_count': user.followers.count(),  # تعداد دنبال‌کنندگان برای کاربر موردنظر
                'following_count': request.user.following.count()  # تعداد دنبال‌شده‌های کاربری که درخواست داده
            })

        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'})

    return JsonResponse({'error': 'Invalid request'})


def followers_list(request, username):
    profile_user = get_object_or_404(User, username=username)

    all_followers = Contact.objects.filter(
        user_to=profile_user
    ).select_related('user_from')

    paginator = Paginator(all_followers, 10)
    page = request.GET.get('page')

    try:
        followers = paginator.page(page)
    except PageNotAnInteger:
        followers = paginator.page(1)
    except EmptyPage:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return HttpResponse('')
        followers = paginator.page(paginator.num_pages)

    context = {
        'profile_user': profile_user,
        'followers': followers,
        'all_followers': all_followers,
        'is_me': request.user == profile_user,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/profile/followers_list_ajax.html', context)

    return render(request, 'social/profile/profile_followers_list.html', context)


def following_list(request, username):
    profile_user = get_object_or_404(User, username=username)

    all_following = Contact.objects.filter(
        user_from=profile_user
    ).select_related('user_to')

    paginator = Paginator(all_following, 10)
    page = request.GET.get('page')

    try:
        following = paginator.page(page)
    except PageNotAnInteger:
        following = paginator.page(1)
    except EmptyPage:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return HttpResponse('')
        following = paginator.page(paginator.num_pages)

    context = {
        'profile_user': profile_user,
        'following': following,
        'all_following': all_following,
        'is_me': request.user == profile_user,
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/profile/following_list_ajax.html', context)

    return render(request, 'social/profile/profile_following_list.html', context)


def profile_about(request, username):
    profile_user = get_object_or_404(User, username=username)

    return render(request, 'social/profile/profile_about.html', {'profile_user': profile_user,
                                                                 'is_me': request.user == profile_user, })


from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404


def edit_user(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_me = (request.user == profile_user)

    # اگر متد POST بود و کاربر صاحب پروفایل بود
    if request.method == "POST":
        if not is_me:
            return JsonResponse({'status': 'error', 'message': 'عدم دسترسی'}, status=403)

        user_form = EditUserForm(request.POST, request.FILES, instance=request.user)
        if user_form.is_valid():
            user_form.save()
            return JsonResponse({'status': 'success', 'message': 'تغییرات با موفقیت ذخیره شد.'})
        else:
            # ارسال خطاها به صورت JSON برای SweetAlert
            return JsonResponse({'status': 'error', 'errors': user_form.errors.get_json_data()}, status=400)

    # اگر متد GET بود یا هر حالت دیگری، فرم را مقداردهی کن
    user_form = EditUserForm(instance=request.user)

    context = {
        'profile_user': profile_user,
        'is_me': is_me,
        'user_form': user_form,
    }
    return render(request, "social/profile/profile_edit_user.html", context)


def upload_profile_images(request):
    if request.method == "POST" and request.FILES:
        user = request.user
        if 'photo' in request.FILES:
            user.photo = request.FILES['photo']
            user.save()
            return JsonResponse({'status': 'success', 'url': user.photo.url})

        if 'background_image' in request.FILES:
            user.background_image = request.FILES['background_image']
            user.save()
            return JsonResponse({'status': 'success', 'url': user.background_image.url})

    return JsonResponse({'status': 'error'}, status=400)


@login_required
def notifications_list(request):
    # دریافت تمام نوتیفیکیشن‌های کاربر فعلی
    notifications = request.user.notifications.all()
    # بررسی اینکه آیا اعلان خوانده‌نشده‌ای وجود دارد یا خیر
    has_unread = notifications.filter(is_read=False).exists()

    context = {
        'notifications': notifications,
        'has_unread': has_unread
    }
    return render(request, 'social/notifications.html', context)


@login_required
def mark_notification_read(request):
    if request.method == 'POST':
        noti_id = request.POST.get('notification_id')
        try:
            notification = Notification.objects.get(id=noti_id, receiver=request.user)
            notification.is_read = True
            notification.save()
            return JsonResponse({'status': 'success'})
        except Notification.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'اعلان یافت نشد'}, status=44)
    return JsonResponse({'status': 'error'}, status=400)


@login_required
def mark_all_notifications_read(request):
    if request.method == 'POST':
        # آپدیت گروهی تمام اعلان‌های خوانده نشده کاربر
        request.user.notifications.filter(is_read=False).update(is_read=True)
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)


def trending_tags_list(request):
    seven_days_ago = now() - timedelta(days=7)

    tags = Tag.objects.filter(
        post__created__gte=seven_days_ago
    ).annotate(
        num_posts=Count('post', distinct=True),
        num_likes=Count('post__likes', distinct=True),
        num_comments=Count('post__comments', distinct=True),
    ).distinct()

    trending_tags = []

    for tag in tags:
        # امتیاز ترکیبی: پست‌ها وزن بیشتر، بعد لایک، بعد کامنت
        score = (tag.num_posts * 3) + (tag.num_likes * 2) + (tag.num_comments * 1)

        recent_posts = (
            Post.objects.filter(tags__id=tag.id)
            .order_by('-created')
            .prefetch_related('images')[:3]
        )

        trending_tags.append({
            'name': tag.name,
            'slug': tag.slug,
            'num_posts': tag.num_posts,
            'num_likes': tag.num_likes,
            'num_comments': tag.num_comments,
            'score': score,
            'recent_posts': recent_posts,
        })

    # مرتب‌سازی بر اساس امتیاز ترکیبی، نه فقط تعداد پست
    trending_tags.sort(key=lambda x: x['score'], reverse=True)
    trending_tags = trending_tags[:20]

    context = {
        'trending_tags': trending_tags
    }
    return render(request, 'social/trending_tags.html', context)


JALALI_MONTH_NAMES = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]


def _shift_jalali_month(year, month, delta):
    total = (month - 1) + delta
    return year + total // 12, total % 12 + 1


@login_required
def user_analytics(request):
    user = request.user
    DATE_FIELD = 'created'

    total_posts = Post.objects.filter(auther=user).count()

    total_likes = Post.objects.filter(auther=user).aggregate(
        total=Count('likes')
    )['total'] or 0

    total_comments = Comment.objects.filter(post__auther=user).count()

    followers_count = user.followers.count()


    if total_posts > 0:
        engagement_rate = round(((total_likes + total_comments) / total_posts), 1)
    else:
        engagement_rate = 0

    today_j = jdatetime.date.today()
    chart_months = []
    chart_post_counts = []

    for i in range(5, -1, -1):
        jy, jm = _shift_jalali_month(today_j.year, today_j.month, -i)
        ny, nm = _shift_jalali_month(jy, jm, 1)

        month_start = jdatetime.date(jy, jm, 1).togregorian()
        month_end = jdatetime.date(ny, nm, 1).togregorian()

        count = Post.objects.filter(
            auther=user,
            **{f'{DATE_FIELD}__gte': month_start, f'{DATE_FIELD}__lt': month_end}
        ).count()

        chart_months.append(JALALI_MONTH_NAMES[jm - 1])
        chart_post_counts.append(count)

    context = {
        'total_posts': total_posts,
        'total_likes': total_likes,
        'engagement_rate': engagement_rate,
        'followers_count': followers_count,
        'chart_months': chart_months,
        'chart_post_counts': chart_post_counts,
    }
    return render(request, 'social/analytics.html', context)


@login_required
def friend_list(request):
    user = request.user

    # ۱. استخراج آی‌دی تمام کاربرانی که شما آن‌ها را فالو کرده‌اید (در جدول Contact)
    following_ids = user.user_from_set.values_list('user_to_id', flat=True)

    # ۲. گرفتن لیست تمام آن کاربران (چه آنلاین و چه آفلاین)
    friends = User.objects.filter(id__in=following_ids)

    # ۳. ارسال به تمپلیت با نام دقیق friends
    context = {
        'friends': friends,
    }
    return render(request, 'partials/friend-list.html', context)


def contact_view(request):
    if request.method == "POST":
        # دریافت اطلاعات از فرم HTML بر اساس name هایی که تنظیم کردیم
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        company = request.POST.get('company')
        message = request.POST.get('message')

        # ذخیره در دیتابیس
        ContactMessage.objects.create(
            full_name=full_name,
            email=email,
            phone=phone,
            company=company,
            message=message
        )

        # نمایش پیام موفقیت‌آمیز به کاربر و رفرش کردن صفحه
        messages.success(request, 'پیام شما با موفقیت ارسال شد. به زودی با شما تماس می‌گیریم.')
        return redirect('social:contact')  # نام url مربوط به همین صفحه را اینجا قرار دهید

    return render(request, 'social/contact.html')
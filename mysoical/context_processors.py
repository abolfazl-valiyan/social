from .models import Notification
from django.contrib.auth import get_user_model
from django.db.models import Count

from .models import Post, Comment

User = get_user_model()
def unread_notifications_count(request):
    if request.user.is_authenticated:
        # شمارش تعداد نوتیفیکیشن‌های خوانده نشده کاربر فعلی
        count = request.user.notifications.filter(is_read=False).count()
        return {'unread_notifications_count': count}
    return {'unread_notifications_count': 0}



def platform_stats(request):
    total_likes = Post.objects.aggregate(
        total=Count('likes')
    )['total'] or 0

    return {
        'site_total_users': User.objects.count(),
        'site_total_posts': Post.objects.count(),
        'site_total_likes': total_likes,
        'site_total_comments': Comment.objects.count(),
    }


def sidebar_friends_processor(request):
    if request.user.is_authenticated:
        following_ids = request.user.user_from_set.values_list('user_to_id', flat=True)
        # 👈 فیلتر is_online=True اضافه شد
        online_friends = User.objects.filter(id__in=following_ids, is_online=True)
        return {'sidebar_friends': online_friends}

    return {'sidebar_friends': []}
from django.contrib.messages.context_processors import messages
from django.db.models.signals import post_delete, m2m_changed
from django.dispatch import receiver
import os
import shutil
from .models import *
from django.core.mail import send_mail
from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from accounts.models import *


@receiver(post_delete, sender=Post)
def delete_post_images(sender, instance, **kwargs):
    images = instance.images.all()
    for image in images:
        if image.image_file and os.path.isfile(image.image_file.path):
            os.remove(image.image_file.path)

    post_images_folder = os.path.join("media", "post_images")
    if os.path.exists(post_images_folder) and not os.listdir(post_images_folder):
        shutil.rmtree(post_images_folder)


@receiver(post_delete, sender=Image)
def delete_image_file(sender, instance, **kwargs):
    if instance.image_file and os.path.isfile(instance.image_file.path):
        os.remove(instance.image_file.path)


@receiver(m2m_changed, sender=Post.likes.through)
def users_like_changed(sender, instance, **kwargs):
    instance.total_likes = instance.likes.count()
    instance.save()


@receiver(post_delete, sender=Post)
def send_email_delete_post(sender, instance, **kwargs):
    auther = instance.auther
    subject = f"your post has been deleted"
    message = f"your post has been deleted (username: {instance.auther})"
    send_mail(subject, message, 'abolfazlvalian054@gmail.com', [auther.email], fail_silently=False)




# ۱. سیگنال برای کامنت جدید
@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    if created:
        # اگر کسی که کامنت گذاشته، خودش نویسنده پست نباشد
        if instance.user != instance.post.auther:
            Notification.objects.create(
                sender=instance.user,
                receiver=instance.post.auther,
                post=instance.post,
                type='comment',
                comment_excerpt=instance.body
            )


# ۲. سیگنال برای فالو کردن جدید (بر اساس مدل واسط Contact شما)
@receiver(post_save, sender=Contact)
def create_follow_notification(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            sender=instance.user_from,  # کسی که فالو کرده
            receiver=instance.user_to,  # کسی که فالو شده
            type='follow'
        )


# ۳. سیگنال برای لایک جدید (هندل کردن ManyToMany فیلدِ likes در مدل Post)
@receiver(m2m_changed, sender=Post.likes.through)
def create_like_notification(sender, instance, action, pk_set, **kwargs):
    # فقط زمانی که کاربر جدیدی به لایک‌ها اضافه شد (post_add)
    if action == "post_add":
        for user_id in pk_set:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            sender_user = User.objects.get(pk=user_id)

            # اگر لایک‌کننده خودِ نویسنده پست نباشد
            if sender_user != instance.auther:
                Notification.objects.create(
                    sender=sender_user,
                    receiver=instance.auther,
                    post=instance,
                    type='like'
                )

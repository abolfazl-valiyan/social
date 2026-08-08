from django.db import models
from django.contrib.auth.models import AbstractUser
from taggit.managers import TaggableManager
from django.shortcuts import reverse
from django_resized import ResizedImageField
import os
from django.utils.timezone import now
from django.conf import settings

User = settings.AUTH_USER_MODEL


# Create your models here.


class Post(models.Model):
    auther = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_posts')
    Description = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)
    saved_by = models.ManyToManyField(User, related_name='saved_posts')
    tags = TaggableManager()
    total_likes = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created']
        indexes = [
            models.Index(fields=['-created']),
        ]

    def __str__(self):
        return self.auther.first_name

    def get_absolute_url(self):
        return reverse('social:post_detail', args=[self.id])


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')  # اضافه کردن فیلد user
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created']
        indexes = [
            models.Index(fields=['created'])
        ]

    def __str__(self):
        return f"{self.user.username}: {self.post}"


class Image(models.Model):
    def image_upload_path(instance, filename):
        today = now()
        return os.path.join("post_images", f"{today.year}", f"{today.month:02d}", filename)

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='images')
    image_file = ResizedImageField(upload_to=image_upload_path, size=[500, 500], quality=100, crop=['middle', 'center'])
    title = models.CharField(max_length=250, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created']
        indexes = [
            models.Index(fields=['created'])
        ]

    def __str__(self):
        if self.title:
            return self.title
        elif self.image_file:
            return os.path.basename(self.image_file.name)
        else:
            return ""

    def delete(self, *args, **kwargs):
        if self.image_file and os.path.isfile(self.image_file.path):
            os.remove(self.image_file.path)
        super().delete(*args, **kwargs)


class Video(models.Model):
    def video_upload_path(instance, filename):
        today = now()
        return os.path.join("post_videos", f"{today.year}", f"{today.month:02d}", filename)

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='videos')
    video_file = models.FileField(upload_to=video_upload_path)
    title = models.CharField(max_length=250, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created']

    def __str__(self):
        return self.title or os.path.basename(self.video_file.name)

    def delete(self, *args, **kwargs):
        if self.video_file and os.path.isfile(self.video_file.path):
            os.remove(self.video_file.path)
        super().delete(*args, **kwargs)


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('like', 'لایک'),
        ('comment', 'کامنت'),
        ('follow', 'فالو'),
    )

    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    type = models.CharField(max_length=10, choices=NOTIFICATION_TYPES)
    comment_excerpt = models.TextField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f"{self.sender} -> {self.receiver} ({self.type})"

class ContactMessage(models.Model):
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    company = models.CharField(max_length=150, blank=True, null=True)
    message = models.TextField(verbose_name="پیام")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"
        ordering = ['-created_at']

    def __str__(self):
        return f"Message from: {self.full_name}"
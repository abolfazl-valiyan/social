from django.db import models
from django.utils import timezone
from django.urls import reverse
from django.conf import settings


class Category(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)

    def __str__(self):
        return self.title


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status='PB')


class Post(models.Model):
    class Status(models.TextChoices):
        Draft = 'DF', 'draft'
        Published = 'PB', 'published'
        Rejected = 'RJ', 'rejected'

    title = models.CharField(max_length=100)
    description = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    published_date = models.DateTimeField(default=timezone.now, null=True, blank=True)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.Draft)
    image = models.ImageField(upload_to='blog_images/', null=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog:show_details_post", args=[self.id])

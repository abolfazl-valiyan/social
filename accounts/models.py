from django.db import models
from django.contrib.auth.models import AbstractUser
from django.shortcuts import reverse

# Create your models here.
class User(AbstractUser):
    date_of_birth = models.DateField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to="account_images/",blank=True,null=True)
    background_image = models.ImageField(upload_to="account_images/",blank=True,null=True)
    job = models.CharField(max_length=250,blank=True, null=True)
    phone_number = models.CharField(max_length=11,blank=True, null=True,unique=True)
    email = models.EmailField(max_length=250,unique=True)
    following = models.ManyToManyField('self', related_name='followers', through='Contact',symmetrical=False)
    is_online = models.BooleanField(default=False)
    def get_absolute_url(self):
        return reverse('social:profile', args=[self.username])

class Contact(models.Model):
    user_from = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_from_set')
    user_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_to_set')
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        indexes = [
            models.Index(fields=['-created']),
        ]
        ordering = ['-created']

    def __str__(self):
        return f"{self.user_from} follows {self.user_to}"
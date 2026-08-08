from django.contrib import admin
from .models import *
from accounts.models import *
from django.contrib.auth.admin import UserAdmin


# Register your models here.

@admin.register(User)
class CustomUserAdmin(UserAdmin):  # نام کلاس را تغییر دادیم تا با ماژول وارد شده تداخل نداشته باشد
    list_display = ['username', 'phone_number', 'first_name', 'last_name']
    fieldsets = UserAdmin.fieldsets + (
        ("Additional info", {'fields': ('date_of_birth', 'bio', 'job', 'photo', 'phone_number', 'background_image')}),
    )


# 🌟 ۱. ساخت کلاس اینلاین برای عکس‌ها 🌟
class ImageInline(admin.TabularInline):
    model = Image
    extra = 1  # تعداد فرم‌های خالی که برای آپلود عکس جدید زیر پست ظاهر می‌شوند
    fields = ['image_file']  # فیلد اصلی آپلود عکس (اگر فیلد دیگری مثل title داری می‌توانید اضافه کنی)
class VideoInline(admin.TabularInline):
    model = Video
    extra = 1
    fields = ['video_file', 'title']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['auther', 'created']
    ordering = ['created']
    search_fields = ['Description']

    # 🌟 ۲. اضافه کردن اینلاین عکس‌ها به ادمینِ پست 🌟
    inlines = [ImageInline,VideoInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['body', 'created']


# بخش مدیریت مستقل عکس‌ها (اختیاری - اگر دوست داری جدا هم به آن‌ها دسترسی داشته باشی)
@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['post', 'image_file']  # تغییر فیلدها متناسب با مدل واقعی شما
@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['post', 'video_file', 'created']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'created_at')

    list_filter = ('created_at',)

    search_fields = ('full_name', 'email', 'phone', 'message')

    readonly_fields = ('full_name', 'email', 'phone', 'company', 'message', 'created_at')

    def has_add_permission(self, request):
        return False
admin.site.register(Contact)
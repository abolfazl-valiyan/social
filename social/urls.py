"""
URL configuration for social project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('social/', include("mysoical.urls", namespace='social')),
    path('social/chat/', include("chat.urls", namespace='chat')),
    path('social/blog/', include("blog.urls", namespace='blog')),
    path('', include("accounts.urls", namespace='accounts')),
    path('api/v1/accounts/', include('accounts.api.urls')),
    path('api/v1/blog/', include('blog.api.urls')),
    path('api/v1/social/', include('mysoical.api.urls')),
    path('api/v1/chat/', include('chat.api.urls')),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

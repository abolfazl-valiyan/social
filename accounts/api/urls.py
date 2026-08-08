from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import register_api_view, user_profile_api_view, change_password_api_view

urlpatterns = [
    # JWT Token Endpoints
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Functional API Endpoints
    path('register/', register_api_view, name='api_register'),
    path('me/', user_profile_api_view, name='api_profile'),
    path('change-password/', change_password_api_view, name='api_change_password'),
]
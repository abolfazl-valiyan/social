# from django.urls import  path
# from django.contrib.auth import views as auth_views, authenticate
# from . import views
# app_name = 'accounts'
# urlpatterns = [
#
#     path('', auth_views.LoginView.as_view(template_name="authentication/login.html"), name='login'),
#     path('logout/', views.user_logout, name='logout'),
#
#     path('register/', views.register, name='register'),
#     path('user/edit', views.edit_user, name='edit_user'),
#     path('change-password/', auth_views.PasswordChangeView.as_view(success_url='done'), name='change_password'),
#     path('change-password/done/', auth_views.PasswordChangeDoneView.as_view(), name='change_password_done'),
#     path('password-reset/', auth_views.PasswordResetView.as_view(success_url='done'), name='password_reset'),
#     path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
#     path('password-reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(success_url='/password-reset/complete'),
#          name='password_reset_confirm'),
#     path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
#
# ]
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', auth_views.LoginView.as_view(
        template_name='authentication/login.html'  # <<< بدون accounts/
    ), name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('register/', views.register, name='register'),
    # path('user/edit/', views.edit_user, name='edit_user'),

    # تغییر پسورد
    path('change-password/', auth_views.PasswordChangeView.as_view(
        template_name='authentication/password_change_form.html',  # <<< بدون accounts/
        success_url=reverse_lazy('accounts:change_password_done')
    ), name='change_password'),
    path('change-password/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='authentication/password_change_done.html'  # <<< بدون accounts/
    ), name='change_password_done'),

    # Password Reset
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='authentication/password_reset_form.html',  # <<< بدون accounts/
        email_template_name='authentication/password_reset_email.html',
        success_url=reverse_lazy('accounts:password_reset_done')
    ), name='password_reset'),

    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='authentication/password_reset_done.html'  # <<< بدون accounts/
    ), name='password_reset_done'),

    # Password Reset Confirm (صفحه تغییر رمز – با پارامتر)
    path('password-reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='authentication/password_reset_confirm.html',  # یا accounts/registration/...
        success_url=reverse_lazy('accounts:password_reset_complete')
    ), name='password_reset_confirm'),

    # Password Reset Complete (صفحه موفقیت نهایی – بدون پارامتر)
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='authentication/password_reset_complete.html'
    ), name='password_reset_complete'),
]

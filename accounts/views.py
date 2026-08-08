from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm


# Create your views here.
def user_logout(request):
    logout(request)
    # به جای referer، کاربر را مستقیم به صفحه ورود یا صفحه اصلی بفرستید


    return render(request, 'authentication/logged_out.html')


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return render(request, 'authentication/register_done.html', {'user': user})
    else:
        form = UserRegisterForm()

    # در هر دو حالت مقدار برگشتی باید وجود داشته باشد
    return render(request, 'authentication/register.html', {'form': form})

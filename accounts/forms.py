from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User
import  re

class LoginForm(AuthenticationForm):
    username = forms.CharField(max_length=250, required=True, label="Username or Phone Number:")
    password = forms.CharField(max_length=250, required=True, widget=forms.PasswordInput)


class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(max_length=20, widget=forms.PasswordInput, label="Password")
    password2 = forms.CharField(max_length=20, widget=forms.PasswordInput, label="Confirm Password")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name','email']

    def clean_password(self):
        password = self.cleaned_data.get('password')

        if len(password) < 8:
            raise forms.ValidationError("رمز عبور باید حداقل ۸ کاراکتر باشد.")

        if password.isdigit():
            raise forms.ValidationError("رمز عبور نمی‌تواند فقط شامل اعداد باشد.")

        if not re.search(r'[A-Za-z]', password) or not re.search(r'[0-9]', password):
            raise forms.ValidationError("رمز عبور باید ترکیبی از حروف و اعداد باشد.")

        return password

    def clean_password2(self):
        cd = self.cleaned_data
        password = cd.get('password')  # استفاده از get به جای دسترسی مستقیم
        password2 = cd.get('password2')

        if password and password2 and password != password2:
            raise forms.ValidationError("رمز عبور و تکرار آن مطابقت ندارند.")

        return password2

    # def clean_phone_number(self):
    #     phone_number = self.cleaned_data['phone_number']
    #     if User.objects.filter(phone_number=phone_number).exists():
    #         raise forms.ValidationError("Phone number already exists")
    #     return phone_number

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

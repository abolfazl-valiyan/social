from django import forms
from .models import Post,Comment
from accounts.models import User


class EditUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username','first_name', 'last_name', 'email','phone_number','date_of_birth','bio','job']

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام کاربری'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام خانوادگی'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ایمیل'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شماره تماس'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'job': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شغل'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'درباره خودتان بنویسید...', 'rows': 4}),
        }
    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number']
        if User.objects.exclude(id=self.instance.id).filter(phone_number=phone_number).exists():
            raise forms.ValidationError("این شماره تلفن قبلا استفاده شده است.")
        return phone_number
    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.exclude(id=self.instance.id).filter(username=username).exists():
            raise forms.ValidationError("این نام کاربری قبلا استفاده شده است.")
        return username
class TitleForm(forms.Form):
    Subject_choices = (
        ("پیشنهاد", "پیشنهاد"),
        ("انتقاد", "انتقاد"),
        ("گزارش", "گزارش")
    )
    message = forms.CharField(widget=forms.Textarea, required=True)
    name = forms.CharField(max_length=250, required=True, widget=forms.TextInput(attrs={'class': 'name'}))
    email = forms.EmailField()
    phone = forms.CharField(max_length=11, required=True)
    subject = forms.ChoiceField(choices=Subject_choices, required=True)

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if phone:
            if not phone.isnumeric():
                raise forms.ValidationError("Phone number invalid")
            else:
                return phone


from django import forms
from .models import Post

class PostCreateForm(forms.ModelForm):
    tags = forms.CharField(
        max_length=255,
        required=True,
        error_messages={'required': 'لطفاً حداقل یک تگ وارد کنید.'},
        widget=forms.TextInput(attrs={
            'placeholder': 'تگ‌ها (با کاما جدا کنید: ورزشی, خبری)',
            'style': 'width: 100%; padding: 5px; border: 1px solid #eee; border-radius: 4px; font-size: 12px;'
        })
    )

    class Meta:
        model = Post
        fields = ['Description']
        widgets = {
            'Description': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'چیزی بنویس...'
            })
        }
        error_messages = {
            'Description': {
                'required': 'لطفاً متنی برای پست بنویسید.',
            }
        }

    def clean_Description(self):
        description = self.cleaned_data.get('Description', '').strip()
        if not description:
            raise forms.ValidationError('لطفاً متنی برای پست بنویسید.')
        return description

    def clean_tags(self):
        tags = self.cleaned_data.get('tags', '').strip()
        if not tags:
            raise forms.ValidationError('لطفاً حداقل یک تگ وارد کنید.')
        return tags
class SearchPost(forms.Form):
    query = forms.CharField()
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={'class': 'body', 'placeholder': 'text'}),
        }
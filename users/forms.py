import re
from django import forms
from django.contrib.auth import authenticate
from users.models import User


class RegisterForm(forms.Form):
    name = forms.CharField(
        label='Имя',
        max_length=124,
        widget=forms.TextInput(attrs={'class': 'input', 'placeholder': 'Имя'})
    )
    surname = forms.CharField(
        label='Фамилия',
        max_length=124,
        widget=forms.TextInput(attrs={'class': 'input', 'placeholder': 'Фамилия'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'input', 'placeholder': 'email@example.com'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'input', 'placeholder': '••••••••'})
    )

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует.')
        return email


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'input', 'placeholder': 'email@example.com'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'input', 'placeholder': '••••••••'})
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        self._user = None

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get('email')
        password = cleaned.get('password')
        if email and password:
            user = authenticate(self.request, email=email, password=password)
            if user is None:
                raise forms.ValidationError('Неверный имейл или пароль')
            self._user = user
        return cleaned

    def get_user(self):
        return self._user


def normalize_phone(phone):
    """Приводит 8XXXXXXXXXX к +7XXXXXXXXXX."""
    phone = phone.strip()
    if phone.startswith('8') and len(phone) == 11:
        phone = '+7' + phone[1:]
    return phone


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'email', 'avatar', 'about', 'phone', 'github_url']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input'}),
            'surname': forms.TextInput(attrs={'class': 'input'}),
            'email': forms.EmailInput(attrs={'class': 'input'}),
            'about': forms.TextInput(attrs={'class': 'input'}),
            'phone': forms.TextInput(attrs={'class': 'input', 'placeholder': '+7XXXXXXXXXX или 8XXXXXXXXXX'}),
            'github_url': forms.URLInput(attrs={'class': 'input', 'placeholder': 'https://github.com/username'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        if not phone:
            return phone
        phone = normalize_phone(phone)
        pattern = r'^(\+7\d{10}|8\d{10})$'
        if not re.match(pattern, phone):
            raise forms.ValidationError(
                'Номер телефона должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX'
            )
        qs = User.objects.filter(phone=phone)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        alt_phone = '8' + phone[2:] if phone.startswith('+7') else '+7' + phone[1:]
        qs2 = User.objects.filter(phone=alt_phone)
        if self.instance.pk:
            qs2 = qs2.exclude(pk=self.instance.pk)
        if qs.exists() or qs2.exists():
            raise forms.ValidationError('Этот номер телефона уже используется другим пользователем.')
        return phone

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url', '')
        if url and 'github.com' not in url:
            raise forms.ValidationError('Ссылка должна вести на GitHub.')
        return url


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        label='Текущий пароль',
        widget=forms.PasswordInput(attrs={'class': 'input'})
    )
    new_password1 = forms.CharField(
        label='Новый пароль',
        widget=forms.PasswordInput(attrs={'class': 'input'})
    )
    new_password2 = forms.CharField(
        label='Подтвердите новый пароль',
        widget=forms.PasswordInput(attrs={'class': 'input'})
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old = self.cleaned_data['old_password']
        if not self.user.check_password(old):
            raise forms.ValidationError('Текущий пароль введён неверно.')
        return old

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password1')
        p2 = cleaned.get('new_password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Новые пароли не совпадают.')
        return cleaned
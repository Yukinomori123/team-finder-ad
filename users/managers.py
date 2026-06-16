from django.contrib.auth.models import BaseUserManager
from django.core.files.base import ContentFile

from users.utils import generate_avatar


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, surname=surname, **extra_fields)
        user.set_password(password)
        avatar_image = generate_avatar(name[0].upper())
        filename = f'avatars/{email.split("@")[0]}_avatar.png'
        user.avatar.save(filename, ContentFile(avatar_image.read()), save=False)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, name, surname, password, **extra_fields)
import io
import random
from PIL import Image, ImageDraw, ImageFont
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, surname=surname, **extra_fields)
        user.set_password(password)
        avatar_image = generate_avatar(name[0].upper())
        filename = f'avatars/{email.split("@")[0]}_avatar.png'
        from django.core.files.base import ContentFile
        user.avatar.save(filename, ContentFile(avatar_image.read()), save=False)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, name, surname, password, **extra_fields)


def generate_avatar(letter):
    """Генерирует аватар с буквой на цветном фоне."""
    colors = [
        '#4A90D9', '#7B68EE', '#48C774', '#FF6B6B',
        '#FFA500', '#20B2AA', '#DA70D6', '#5F9EA0',
    ]
    color = random.choice(colors)
    size = (100, 100)
    img = Image.new('RGB', size, color=color)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 50)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), letter, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size[0] - text_w) / 2 - bbox[0]
    y = (size[1] - text_h) / 2 - bbox[1]
    draw.text((x, y), letter, fill='white', font=font)
    output = io.BytesIO()
    img.save(output, format='PNG')
    output.seek(0)
    return output


class Skill(models.Model):
    name = models.CharField('Название навыка', max_length=124, unique=True)

    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractBaseUser):
    email = models.EmailField('Email', unique=True)
    name = models.CharField('Имя', max_length=124)
    surname = models.CharField('Фамилия', max_length=124)
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True)
    phone = models.CharField('Телефон', max_length=12, blank=True)
    github_url = models.URLField('GitHub', blank=True)
    about = models.TextField('О себе', max_length=256, blank=True)
    is_active = models.BooleanField('Активен', default=True)
    is_staff = models.BooleanField('Администратор', default=False)
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name='users',
        verbose_name='Навыки'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    objects = UserManager()

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f'{self.surname} {self.name}'

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff

    @property
    def full_name(self):
        return f'{self.surname} {self.name}'
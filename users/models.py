from django.contrib.auth.models import AbstractBaseUser
from django.db import models

from users.managers import UserManager


SKILL_NAME_MAX_LENGTH = 124
NAME_MAX_LENGTH = 124
SURNAME_MAX_LENGTH = 124
PHONE_MAX_LENGTH = 12
ABOUT_MAX_LENGTH = 256


class Skill(models.Model):
    name = models.CharField(
        'Название навыка',
        max_length=SKILL_NAME_MAX_LENGTH,
        unique=True,
    )

    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractBaseUser):
    email = models.EmailField('Email', unique=True)
    name = models.CharField('Имя', max_length=NAME_MAX_LENGTH)
    surname = models.CharField('Фамилия', max_length=SURNAME_MAX_LENGTH)
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True)
    phone = models.CharField('Телефон', max_length=PHONE_MAX_LENGTH, blank=True)
    github_url = models.URLField('GitHub', blank=True)
    about = models.TextField('О себе', max_length=ABOUT_MAX_LENGTH, blank=True)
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
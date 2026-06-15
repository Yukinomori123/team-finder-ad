# TeamFinder — Вариант 2: Навыки пользователей + фильтрация по навыкам

Платформа для поиска единомышленников и команды для pet-проектов.

---

## 1. Виртуальное окружение

1. Создайте виртуальное окружение:

   python -m venv venv

2. Активируйте окружение:

   Windows (PowerShell):
   venv\Scripts\Activate.ps1

   Windows (cmd):
   venv\Scripts\activate

   Linux/Mac:
   source venv/bin/activate

3. Установите зависимости:

   pip install -r requirements.txt

---

## 2. Создание .env

Скопируйте пример и заполните своими значениями:

   cp .env_example .env

Содержимое .env:

   SECRET_KEY=ваш-секретный-ключ
   DJANGO_DEBUG=True
   ALLOWED_HOSTS=localhost 127.0.0.1

   POSTGRES_DB=teamfinder
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=postgres
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432

   TASK_VERSION=2

TASK_VERSION=2 означает что используются шаблоны из папки templates_var2

Сгенерировать SECRET_KEY можно командой:
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

Переменные окружения:

   SECRET_KEY        — Секретный ключ Django
   DJANGO_DEBUG      — Режим отладки (True при разработке)
   POSTGRES_DB       — Имя базы данных PostgreSQL
   POSTGRES_USER     — Имя пользователя PostgreSQL
   POSTGRES_PASSWORD — Пароль пользователя PostgreSQL
   POSTGRES_HOST     — Адрес сервера БД (localhost при разработке)
   POSTGRES_PORT     — Порт подключения к БД (по умолчанию 5432)
   TASK_VERSION      — Номер варианта задания (2)

---

## 3. Запуск PostgreSQL через Docker

Запустить:
   docker compose up -d

Остановить:
   docker compose down

После запуска база данных доступна по адресу localhost:5432

---

## 4. Применение миграций

   python manage.py makemigrations users
   python manage.py makemigrations projects
   python manage.py migrate

---

## 5. Создание суперпользователя

Через Django shell (рекомендуется на Windows):

   python manage.py shell

Затем в shell введите построчно:

   from users.models import User
   User.objects.create_superuser(
       email='admin@admin.com',
       name='Admin',
       surname='Admin',
       password='admin123'
   )
   exit()

Или через management command:
   python manage.py create_admin

---

## 6. Запуск сервера

   python manage.py runserver

Проект доступен по адресу:   http://localhost:8000
Панель администратора:        http://localhost:8000/admin/

Данные для входа в админку:
   Email:  admin@admin.com
   Пароль: admin123


---

## Особенности Варианта 2

Навыки пользователей:
   - На странице пользователя отображается блок "Навыки"
   - Владелец профиля может добавлять и удалять навыки
   - Добавление с автодополнением без перезагрузки страницы
   - Если навыка нет в базе — можно создать новый прямо из интерфейса
   - Удаление навыка происходит без перезагрузки страницы

Фильтрация участников по навыкам:
   - На странице /users/list/ есть панель "Фильтр по навыкам"
   - Клик по тегу формирует URL вида ?skill=<название>
   - Показываются только пользователи с выбранным навыком
   - Активный навык подсвечивается, рядом появляется ссылка "Сбросить"

---

## Где хранится информация о пользователях

В базе данных хранятся следующие таблицы:

   users_user                 Все данные пользователей
   users_skill                Все навыки (Python, Django и т.д.)
   users_user_skills          Связь пользователь <-> навык
   projects_project           Все проекты
   projects_project_participants  Связь проект <-> участник

Поля таблицы users_user:

   id            Уникальный ID
   email         Email (используется как логин)
   password      Хэш пароля (не сам пароль)
   name          Имя пользователя
   surname       Фамилия пользователя
   avatar        Путь к файлу аватара
   phone         Номер телефона
   github_url    Ссылка на GitHub профиль
   about         Описание профиля (о себе)
   is_active     Активен ли аккаунт
   is_staff      Является ли администратором

Файлы аватаров хранятся в папке:

   media/
   +-- avatars/
       +-- username_avatar.png    генерируется автоматически при регистрации

Аватар генерируется автоматически при регистрации:
первая буква имени пользователя на цветном фоне.
Если пользователь загружает свой аватар — он заменяет автоматический.

---

## Просмотр данных через админку

Зайдите на http://localhost:8000/admin/

Там вы увидите:
   Users    — все пользователи с их данными и навыками
   Skills   — все навыки в системе
   Projects — все проекты

---

## Просмотр данных через Django shell

Запустите:
   python manage.py shell

Примеры команд:

   from users.models import User, Skill
   from projects.models import Project

   # Все пользователи
   User.objects.all()

   # Найти пользователя по email
   user = User.objects.get(email='admin@admin.com')
   print(user.name, user.surname)

   # Навыки конкретного пользователя
   user.skills.all()

   # Все навыки в базе
   Skill.objects.all()

   # Все проекты
   Project.objects.all()

   # Проекты конкретного пользователя
   user.owned_projects.all()

   # Проекты в которых участвует пользователь
   user.participated_projects.all()

   # Выйти из shell
   exit()

---

- Вариант задания: 2
- База данных: PostgreSQL (запускается через Docker)
- Авторизация: по email и паролю (не по username)
- Аватар: генерируется автоматически при регистрации пользователя
- Пагинация: 12 элементов на странице
- Автор: Гошенко Владимир
- Ссылка на github: https://github.com/Yukinomori123
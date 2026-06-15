from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.conf import settings

from users.models import User, Skill
from users.forms import RegisterForm, LoginForm, EditProfileForm, ChangePasswordForm


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = User.objects.create_user(
                email=cd['email'],
                name=cd['name'],
                surname=cd['surname'],
                password=cd['password'],
            )
            login(request, user, backend='users.backends.EmailBackend')
            return redirect('projects:list')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.get_user(), backend='users.backends.EmailBackend')
            return redirect('projects:list')
    else:
        form = LoginForm(request=request)
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('projects:list')


def participants_view(request):
    """Список всех пользователей с фильтрацией по навыкам (Вариант 2)."""
    skill_filter = request.GET.get('skill', '')
    all_skills = Skill.objects.all().order_by('name')

    participants = User.objects.filter(is_active=True).order_by('id')
    active_skill = None

    if skill_filter:
        active_skill = Skill.objects.filter(name=skill_filter).first()
        if active_skill:
            participants = participants.filter(skills=active_skill)

    paginator = Paginator(participants, getattr(settings, 'PAGINATE_BY', 12))
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'users/participants.html', {
        'participants': page_obj,
        'all_skills': all_skills,
        'active_skill': active_skill,
    })


def user_detail_view(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id, is_active=True)
    return render(request, 'users/user-details.html', {'user': profile_user})


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('users:user_detail', user_id=request.user.pk)
    else:
        form = EditProfileForm(instance=request.user)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            request.user.set_password(form.cleaned_data['new_password1'])
            request.user.save()
            login(request, request.user, backend='users.backends.EmailBackend')
            return redirect('users:user_detail', user_id=request.user.pk)
    else:
        form = ChangePasswordForm(request.user)
    return render(request, 'users/change_password.html', {'form': form})


def skills_autocomplete(request):
    """GET /users/skills/?q=<запрос> — автодополнение навыков."""
    q = request.GET.get('q', '')
    skills = Skill.objects.filter(name__icontains=q).order_by('name')[:10]
    data = [{'id': s.pk, 'name': s.name} for s in skills]
    return JsonResponse(data, safe=False)


@login_required
@require_POST
def add_skill_view(request, user_id):
    """POST /users/<id>/skills/add — добавить навык пользователю."""
    profile_user = get_object_or_404(User, pk=user_id)
    if request.user.pk != profile_user.pk:
        return JsonResponse({'error': 'Нет прав'}, status=403)

    skill_id = request.POST.get('skill_id')
    name = request.POST.get('name', '').strip()

    created = False
    added = False

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse({'error': 'Нужен skill_id или name'}, status=400)

    if skill not in profile_user.skills.all():
        profile_user.skills.add(skill)
        added = True

    return JsonResponse({
        'skill_id': skill.pk,
        'created': created,
        'added': added,
    })


@login_required
@require_POST
def remove_skill_view(request, user_id, skill_id):
    """POST /users/<user_id>/skills/<skill_id>/remove — удалить навык у пользователя."""
    profile_user = get_object_or_404(User, pk=user_id)
    if request.user.pk != profile_user.pk:
        return JsonResponse({'error': 'Нет прав'}, status=403)

    skill = get_object_or_404(Skill, pk=skill_id)
    if skill not in profile_user.skills.all():
        return JsonResponse({'error': 'Навык не найден у пользователя'}, status=400)

    profile_user.skills.remove(skill)
    return JsonResponse({'status': 'ok'})
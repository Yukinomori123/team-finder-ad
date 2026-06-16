from http import HTTPStatus

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from users.models import User, Skill
from users.forms import (
    RegisterForm,
    LoginForm,
    EditProfileForm,
    ChangePasswordForm,
)
from users.utils import paginate


EMAIL_BACKEND = 'users.backends.EmailBackend'
SKILLS_AUTOCOMPLETE_LIMIT = 10


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend=EMAIL_BACKEND)
            return redirect('projects:list')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.get_user(), backend=EMAIL_BACKEND)
            return redirect('projects:list')
    else:
        form = LoginForm(request=request)
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('projects:list')


def participants_view(request):
    """Список всех пользователей с фильтрацией по навыкам."""
    skill_filter = request.GET.get('skill', '')
    all_skills = Skill.objects.all().order_by('name')

    participants = (
        User.objects
        .filter(is_active=True)
        .select_related()
        .prefetch_related('skills')
        .order_by('id')
    )
    active_skill = None

    if skill_filter:
        active_skill = Skill.objects.filter(name=skill_filter).first()
        if active_skill:
            participants = participants.filter(skills=active_skill)

    page_obj = paginate(request, participants)

    return render(request, 'users/participants.html', {
        'participants': page_obj,
        'all_skills': all_skills,
        'active_skill': active_skill,
    })


def user_detail_view(request, user_id):
    profile_user = (
        User.objects
        .prefetch_related('skills')
        .filter(pk=user_id, is_active=True)
        .first()
    )
    if profile_user is None:
        return render(request, 'users/user_not_found.html', status=HTTPStatus.NOT_FOUND)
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
            login(request, request.user, backend=EMAIL_BACKEND)
            return redirect('users:user_detail', user_id=request.user.pk)
    else:
        form = ChangePasswordForm(request.user)
    return render(request, 'users/change_password.html', {'form': form})


def skills_autocomplete(request):
    """GET /users/skills/?q=<запрос> — автодополнение навыков."""
    query = request.GET.get('q', '')
    skills = (
        Skill.objects
        .filter(name__icontains=query)
        .order_by('name')[:SKILLS_AUTOCOMPLETE_LIMIT]
    )
    data = [{'id': skill.pk, 'name': skill.name} for skill in skills]
    return JsonResponse(data, safe=False)


@login_required
@require_POST
def add_skill_view(request, user_id):
    """POST /users/<id>/skills/add — добавить навык пользователю."""
    profile_user = User.objects.filter(pk=user_id).first()
    if profile_user is None:
        return JsonResponse(
            {'error': 'Пользователь не найден'},
            status=HTTPStatus.NOT_FOUND,
        )
    if request.user.pk != profile_user.pk:
        return JsonResponse(
            {'error': 'Нет прав'},
            status=HTTPStatus.FORBIDDEN,
        )

    skill_id = request.POST.get('skill_id')
    name = request.POST.get('name', '').strip()

    created = False

    if skill_id:
        skill = Skill.objects.filter(pk=skill_id).first()
        if skill is None:
            return JsonResponse(
                {'error': 'Навык не найден'},
                status=HTTPStatus.NOT_FOUND,
            )
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse(
            {'error': 'Нужен skill_id или name'},
            status=HTTPStatus.BAD_REQUEST,
        )

    already_has = profile_user.skills.filter(pk=skill.pk).exists()
    if not already_has:
        profile_user.skills.add(skill)

    return JsonResponse({
        'skill_id': skill.pk,
        'created': created,
        'added': not already_has,
    })


@login_required
@require_POST
def remove_skill_view(request, user_id, skill_id):
    """POST /users/<user_id>/skills/<skill_id>/remove — удалить навык."""
    profile_user = User.objects.filter(pk=user_id).first()
    if profile_user is None:
        return JsonResponse(
            {'error': 'Пользователь не найден'},
            status=HTTPStatus.NOT_FOUND,
        )
    if request.user.pk != profile_user.pk:
        return JsonResponse(
            {'error': 'Нет прав'},
            status=HTTPStatus.FORBIDDEN,
        )

    skill = Skill.objects.filter(pk=skill_id).first()
    if skill is None:
        return JsonResponse(
            {'error': 'Навык не найден'},
            status=HTTPStatus.NOT_FOUND,
        )

    if not profile_user.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {'error': 'Навык не найден у пользователя'},
            status=HTTPStatus.BAD_REQUEST,
        )

    profile_user.skills.remove(skill)
    return JsonResponse({'status': 'ok'})
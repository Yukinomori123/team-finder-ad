from http import HTTPStatus

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.conf import settings

from projects.models import Project, STATUS_OPEN, STATUS_CLOSED
from projects.forms import ProjectForm


DEFAULT_PAGINATE_BY = 12


def paginate(request, queryset, per_page=None):
    """Универсальная функция пагинации."""
    per_page = per_page or getattr(settings, 'PAGINATE_BY', DEFAULT_PAGINATE_BY)
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def project_list_view(request):
    """Главная страница — список всех проектов, отсортированных от новых к старым."""
    projects = (
        Project.objects
        .select_related('owner')
        .prefetch_related('participants')
        .order_by('-created_at')
    )
    page_obj = paginate(request, projects)
    return render(request, 'projects/project_list.html', {'projects': page_obj})


def project_detail_view(request, project_id):
    """Страница одного проекта."""
    project = get_object_or_404(
        Project.objects.select_related('owner').prefetch_related('participants'),
        pk=project_id
    )
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
def create_project_view(request):
    """Создание нового проекта."""
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect('projects:detail', project_id=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/create-project.html', {
        'form': form,
        'is_edit': False,
    })


@login_required
def edit_project_view(request, project_id):
    """Редактирование проекта."""
    project = get_object_or_404(Project, pk=project_id, owner=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect('projects:detail', project_id=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/create-project.html', {
        'form': form,
        'is_edit': True,
        'project': project,
    })


@login_required
@require_POST
def complete_project_view(request, project_id):
    """POST /projects/<id>/complete/ — завершить проект."""
    project = Project.objects.filter(pk=project_id).first()
    if project is None:
        return JsonResponse(
            {'error': 'Проект не найден'},
            status=HTTPStatus.NOT_FOUND,
        )
    if project.owner != request.user:
        return JsonResponse(
            {'error': 'Нет прав'},
            status=HTTPStatus.FORBIDDEN,
        )
    if project.status != STATUS_OPEN:
        return JsonResponse(
            {'error': 'Проект уже закрыт'},
            status=HTTPStatus.BAD_REQUEST,
        )
    project.status = STATUS_CLOSED
    project.save()
    return JsonResponse({'status': 'ok', 'project_status': STATUS_CLOSED})


@login_required
@require_POST
def toggle_participate_view(request, project_id):
    """POST /projects/<id>/toggle-participate — присоединиться/покинуть проект."""
    project = Project.objects.filter(pk=project_id).first()
    if project is None:
        return JsonResponse(
            {'error': 'Проект не найден'},
            status=HTTPStatus.NOT_FOUND,
        )
    user = request.user
    is_participant = project.participants.filter(pk=user.pk).exists()
    if is_participant:
        project.participants.remove(user)
    else:
        project.participants.add(user)
    return JsonResponse({'status': 'ok', 'participating': not is_participant})
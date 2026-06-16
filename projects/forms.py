from django import forms

from projects.models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'github_url', 'status']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input',
                'placeholder': 'Название проекта'
            }),
            'description': forms.Textarea(attrs={
                'class': 'textarea',
                'placeholder': 'Опишите ваш проект...',
                'rows': 4,
            }),
            'github_url': forms.URLInput(attrs={
                'class': 'input',
                'placeholder': 'https://github.com/user/repository'
            }),
            'status': forms.Select(attrs={'class': 'select'}),
        }
        labels = {
            'name': 'Название проекта *',
            'description': 'Описание проекта',
            'github_url': 'Ссылка на GitHub репозиторий',
            'status': 'Статус',
        }

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url', '')
        if url and 'github.com' not in url:
            raise forms.ValidationError('Ссылка должна вести на GitHub.')
        return url
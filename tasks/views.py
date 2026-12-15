from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Task


@login_required
def home(request):
    query = request.GET.get('q', '').strip()
    all_tasks = Task.objects.filter(user=request.user)
    total = all_tasks.count()
    done = all_tasks.filter(completed=True).count()

    tasks = all_tasks.order_by('completed', '-created_at')
    if query:
        tasks = tasks.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    return render(request, 'tasks/index.html', {
        'tasks': tasks,
        'query': query,
        'total': total,
        'done': done,
    })


@login_required
def add_task(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'medium')
        due_date = request.POST.get('due_date') or None

        if priority not in ('low', 'medium', 'high'):
            priority = 'medium'

        if title:
            Task.objects.create(
                user=request.user,
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
            )
    return redirect('home')


@login_required
def toggle_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.completed = not task.completed
        task.save()
    return redirect('home')


@login_required
def delete_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.delete()
    return redirect('home')


def register(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})
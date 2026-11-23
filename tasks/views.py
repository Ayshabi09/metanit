from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Task


def home(request):
    query = request.GET.get('q', '').strip()
    tasks = Task.objects.all().order_by('-created_at')
    if query:
        tasks = tasks.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    return render(request, 'tasks/index.html', {'tasks': tasks, 'query': query})


def add_task(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()

        if title:
            Task.objects.create(title=title, description=description)

    return redirect('home')


def toggle_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.completed = not task.completed
    task.save()
    return redirect('home')


def delete_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        task.delete()

    return redirect('home')
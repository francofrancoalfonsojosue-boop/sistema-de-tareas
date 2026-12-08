from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.utils import timezone
from .forms import TaskForm
from .models import Task


def home(request):
    return render(request, 'paginainicio.html')


def signup(request):
    if request.method == 'GET':
        return render(request, 'paginaRegistro.html')
    if request.POST['password1'] != request.POST['password2']:
        return render(request, 'paginaRegistro.html', {'error': 'Password do not match'})
    try:
        user = User.objects.create_user(
            username=request.POST['username'],
            password=request.POST['password1'])
        login(request, user)
        return redirect('tasks')
    except IntegrityError:
        return render(request, 'paginaRegistro.html', {'error': 'Username already exists'})


def signin(request):
    if request.method == 'GET':
        return render(request, 'signin.html', {'form': AuthenticationForm})
    user = authenticate(request, username=request.POST['username'],
                        password=request.POST['password'])
    if user is None:
        return render(request, 'signin.html', {'error': 'Username or password is incorrect'})
    login(request, user)
    return redirect('tasks')


@login_required
def signout(request):
    logout(request)
    return redirect('home')


@login_required
def tasks(request):
    lista = Task.objects.filter(user=request.user, datecompleted__isnull=True)
    return render(request, 'tasks.html', {'tasks': lista, 'tipopagina': 'Tareas Pendientes'})


@login_required
def tasks_completed(request):
    lista = Task.objects.filter(user=request.user, datecompleted__isnull=False).order_by('-datecompleted')
    return render(request, 'tasks.html', {'tasks': lista, 'tipopagina': 'Tareas Completadas'})


@login_required
def create_task(request):
    if request.method == 'GET':
        return render(request, 'create_task.html', {'form': TaskForm})
    form = TaskForm(request.POST)
    try:
        new_task = form.save(commit=False)
        new_task.user = request.user
        new_task.save()
        return redirect('tasks')
    except ValueError:
        return render(request, 'create_task.html', {'form': form, 'error': 'Ingrese datos válidos'})


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == 'GET':
        form = TaskForm(instance=task)
        return render(request, 'task_detail.html', {'task': task, 'form': form})
    form = TaskForm(request.POST, instance=task)
    try:
        form.save()
        return redirect('tasks')
    except ValueError:
        return render(request, 'task_detail.html',
                      {'task': task, 'form': form, 'error': 'Error al actualizar la tarea'})


@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == 'POST':
        task.datecompleted = timezone.now()
        task.save()
    return redirect('tasks')


@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == 'POST':
        task.delete()
    return redirect('tasks')



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Task
from .forms import TaskForm, CustomUserCreationForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')  # or another page if already logged in

    if request.method == 'POST':
        username = request.POST.get('username')  # use 'username' to match your form
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('task_list')  # redirect after login
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'tasks/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have logged out successfully!')
    return redirect('login_view')


def register(request):
    print("Request method:", request.method)

    if request.user.is_authenticated:
        print("User already logged in!")
        return redirect('task_list')

    if request.method == 'POST':
        print("POST request received")
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('task_list')
        print("Form is invalid")
    else:
        print("GET request received")
        form = CustomUserCreationForm()

    return render(request, 'tasks/register.html', {'form': form})


@login_required(login_url='login_view')
def task_list(request):
    search_query = request.GET.get('search', '')

    tasks = Task.objects.filter(user=request.user)

    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Pagination
    paginator = Paginator(tasks, 10)  # 10 tasks per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required(login_url='login_view')
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required(login_url='login_view')
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('task_list')
    else:
        form = TaskForm()

    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})


@login_required(login_url='login_view')
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/task_form.html', {
        'form': form,
        'title': 'Update Task',
        'task': task
    })


@login_required(login_url='login_view')
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('task_list')

    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required(login_url='login_view')
def task_toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    messages.success(request, f'Task marked as {"completed" if task.completed else "incomplete"}!')
    return redirect('task_list')
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from .models import Project, ProjectMember, Task, TaskComment
from .forms import AddMemberForm, SignUpForm, ProjectForm, TaskForm, TaskCommentForm
from .permissions import (
    can_edit_task,
    can_update_task_status,
    is_project_admin,
    is_project_member,
)


def authenticate_with_email(request, email, password):
    try:
        user = User.objects.get(email__iexact=email.strip())
    except User.DoesNotExist:
        return None

    return authenticate(request, username=user.username, password=password)


def flash_form_errors(request, form):
    for field, errors in form.errors.items():
        label = 'Form' if field == '__all__' else field.replace('_', ' ').title()
        for error in errors:
            messages.error(request, f'{label}: {error}')


# Authentication Views
def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Store user type in session for post-login flow
            request.session['new_user_type'] = form.cleaned_data.get('user_type', 'creator')
            
            login(request, user)
            messages.success(request, 'Signup successful!')
            
            # Redirect based on user type
            user_type = request.session.get('new_user_type')
            if user_type == 'creator':
                messages.info(request, 'Welcome! Create your first project as Admin.')
                return redirect('create_project')
            else:
                messages.info(request, 'Welcome! Wait for an admin to add you to a project.')
                return redirect('dashboard')
        else:
            flash_form_errors(request, form)
    else:
        form = SignUpForm()
    
    return render(request, 'auth/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate_with_email(request, email, password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Welcome back!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password')
    
    return render(request, 'auth/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')


# Dashboard Views
@login_required
def dashboard(request):
    """Main dashboard showing overview of tasks and projects"""
    projects = request.user.projects.all()
    
    can_create_projects = True
    
    # Get all tasks assigned to user
    assigned_tasks = Task.objects.filter(assigned_to=request.user)
    
    # Get all tasks from projects owned by user
    owned_project_tasks = Task.objects.filter(project__owner=request.user)[:5]
    
    # Count tasks by status
    todo_tasks = assigned_tasks.filter(status='todo')
    in_progress_tasks = assigned_tasks.filter(status='in_progress')
    done_tasks = assigned_tasks.filter(status='done')
    
    # Get overdue tasks
    overdue_tasks = assigned_tasks.filter(due_date__lt=timezone.now(), status__in=['todo', 'in_progress'])
    
    context = {
        'projects': projects,
        'can_create_projects': can_create_projects,
        'assigned_tasks': assigned_tasks[:5],
        'owned_project_tasks': owned_project_tasks,
        'todo_count': todo_tasks.count(),
        'in_progress_count': in_progress_tasks.count(),
        'done_count': done_tasks.count(),
        'overdue_tasks': overdue_tasks,
        'overdue_count': overdue_tasks.count(),
    }
    
    return render(request, 'dashboard/dashboard.html', context)


# Project Views
@login_required
def projects_list(request):
    """List all projects user is a member of"""
    projects = request.user.projects.all()
    return render(request, 'projects/projects_list.html', {'projects': projects})


@login_required
def tasks_kanban(request):
    """Show all tasks grouped by project in kanban board"""
    # Get all projects user is a member of
    projects = request.user.projects.all()
    
    # Get all tasks from these projects grouped by project
    tasks_by_project = {}
    for project in projects:
        tasks = project.tasks.all()

        def tasks_for_status(status):
            status_tasks = list(tasks.filter(status=status))
            for task in status_tasks:
                task.can_move = can_update_task_status(request.user, task)
            return status_tasks

        tasks_by_project[project] = {
            'todo': tasks_for_status('todo'),
            'in_progress': tasks_for_status('in_progress'),
            'done': tasks_for_status('done'),
        }
    
    context = {
        'tasks_by_project': tasks_by_project,
        'projects': projects,
    }
    
    return render(request, 'tasks/kanban.html', context)


@login_required
def project_detail(request, project_id):
    """Show project details and tasks"""
    project = get_object_or_404(Project, id=project_id)
    
    # Check if user is member
    if not is_project_member(request.user, project):
        messages.error(request, 'You do not have access to this project')
        return redirect('projects')
    
    tasks = project.tasks.all()
    members = project.projectmember_set.all()
    
    context = {
        'project': project,
        'tasks': tasks,
        'members': members,
        'is_admin': is_project_admin(request.user, project),
    }
    
    return render(request, 'projects/project_detail.html', context)


@login_required
def create_project(request):
    """Create a new project for the current user."""
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            ProjectMember.objects.create(user=request.user, project=project, role='admin')
            # Clear the new_user_type session after first project creation
            if 'new_user_type' in request.session:
                del request.session['new_user_type']
            messages.success(request, 'Project created successfully!')
            return redirect('project_detail', project_id=project.id)
        flash_form_errors(request, form)
    else:
        form = ProjectForm()
    
    return render(request, 'projects/create_project.html', {'form': form})


@login_required
def edit_project(request, project_id):
    """Edit project (admin only)"""
    project = get_object_or_404(Project, id=project_id)
    
    if not is_project_admin(request.user, project):
        messages.error(request, 'Only project admins can edit this project.')
        return redirect('project_detail', project_id=project.id)
    
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', project_id=project.id)
        flash_form_errors(request, form)
    else:
        form = ProjectForm(instance=project)
    
    return render(request, 'projects/edit_project.html', {'form': form, 'project': project})


@login_required
def add_member(request, project_id):
    """Add member to project (admin only)"""
    project = get_object_or_404(Project, id=project_id)
    
    if not is_project_admin(request.user, project):
        messages.error(request, 'Only project admins can add members.')
        return redirect('project_detail', project_id=project.id)
    
    if request.method == 'POST':
        form = AddMemberForm(request.POST, project=project)
        if form.is_valid():
            user = form.get_user()
            ProjectMember.objects.create(
                user=user,
                project=project,
                role=form.cleaned_data['role'],
            )
            messages.success(request, f'{user.email} added to project!')
            return redirect('project_detail', project_id=project.id)
        flash_form_errors(request, form)
    else:
        form = AddMemberForm(project=project)

    return render(request, 'projects/add_member.html', {'project': project, 'form': form})


@login_required
def remove_member(request, project_id, member_id):
    """Remove member from project (admin only)"""
    project = get_object_or_404(Project, id=project_id)
    
    if not is_project_admin(request.user, project):
        messages.error(request, 'Only project admins can remove members.')
        return redirect('project_detail', project_id=project.id)
    
    user = get_object_or_404(User, id=member_id)
    if user == project.owner:
        messages.error(request, 'Cannot remove project owner')
    else:
        project.members.remove(user)
        ProjectMember.objects.filter(user=user, project=project).delete()
        messages.success(request, f'{user.email} removed from project!')
    
    return redirect('project_detail', project_id=project.id)


# Task Views
@login_required
def create_task(request, project_id):
    """Create a new task in a project"""
    project = get_object_or_404(Project, id=project_id)
    
    if not is_project_member(request.user, project):
        messages.error(request, 'You do not have access to this project')
        return redirect('projects')
    
    # Check if user is project admin (owner or admin role)
    is_admin = is_project_admin(request.user, project)
    
    if request.method == 'POST':
        form = TaskForm(
            request.POST,
            project=project,
            current_user=request.user,
            can_assign_any=is_admin,
        )
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('project_detail', project_id=project.id)
        flash_form_errors(request, form)
    else:
        form = TaskForm(
            project=project,
            current_user=request.user,
            can_assign_any=is_admin,
        )
    
    return render(request, 'tasks/create_task.html', {'form': form, 'project': project, 'is_admin': is_admin})


@login_required
def edit_task(request, task_id):
    """Edit a task"""
    task = get_object_or_404(Task, id=task_id)
    project = task.project
    
    if not is_project_member(request.user, project):
        messages.error(request, 'You do not have access to this task')
        return redirect('projects')

    if not can_edit_task(request.user, task):
        messages.error(request, 'Only project admins or the task creator can edit this task.')
        return redirect('task_detail', task_id=task.id)
    
    # Check if user is project admin (owner or admin role)
    is_admin = is_project_admin(request.user, project)
    
    if request.method == 'POST':
        form = TaskForm(
            request.POST,
            instance=task,
            project=project,
            current_user=request.user,
            can_assign_any=is_admin,
        )
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('task_detail', task_id=task.id)
        flash_form_errors(request, form)
    else:
        form = TaskForm(
            instance=task,
            project=project,
            current_user=request.user,
            can_assign_any=is_admin,
        )
    
    return render(request, 'tasks/edit_task.html', {'form': form, 'task': task, 'is_admin': is_admin})


@login_required
def task_detail(request, task_id):
    """Show task details with comments"""
    task = get_object_or_404(Task, id=task_id)
    project = task.project
    
    if not is_project_member(request.user, project):
        messages.error(request, 'You do not have access to this task')
        return redirect('projects')
    
    comments = task.comments.all()
    
    if request.method == 'POST':
        form = TaskCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()
            return redirect('task_detail', task_id=task.id)
    else:
        form = TaskCommentForm()
    
    context = {
        'task': task,
        'comments': comments,
        'form': form,
        'is_admin': is_project_admin(request.user, project),
        'can_edit_task': can_edit_task(request.user, task),
        'can_update_status': can_update_task_status(request.user, task),
    }
    
    return render(request, 'tasks/task_detail.html', context)


@login_required
def delete_task(request, task_id):
    """Delete a task"""
    task = get_object_or_404(Task, id=task_id)
    project = task.project
    
    if not is_project_admin(request.user, project):
        messages.error(request, 'Only project admins can delete tasks.')
        return redirect('task_detail', task_id=task.id)
    
    if request.method == 'POST':
        project_id = project.id
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('project_detail', project_id=project_id)
    
    return render(request, 'tasks/delete_task.html', {'task': task})

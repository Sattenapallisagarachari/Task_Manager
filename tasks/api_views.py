from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Project, ProjectMember, Task
from .permissions import can_edit_task, can_update_task_status, is_project_admin
from .serializers import (
    ProjectMemberRoleSerializer,
    ProjectMemberSerializer,
    ProjectMemberWriteSerializer,
    ProjectSerializer,
    TaskDetailSerializer,
    TaskSerializer,
    UserSummarySerializer,
)


def authenticate_with_email(request, email, password):
    try:
        user = User.objects.get(email__iexact=email.strip())
    except User.DoesNotExist:
        return None

    return authenticate(request, username=user.username, password=password)


def get_project_queryset(user):
    return Project.objects.filter(
        Q(projectmember__user=user) | Q(owner=user)
    ).distinct().select_related('owner')


def get_task_queryset(user):
    return Task.objects.filter(
        Q(project__projectmember__user=user) | Q(project__owner=user)
    ).distinct().select_related('project', 'assigned_to', 'created_by')


class SessionLoginApiView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'detail': 'Email and password are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate_with_email(request, email, password)
        if user is None:
            return Response(
                {'detail': 'Invalid email or password.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        login(request, user)
        return Response(UserSummarySerializer(user).data)


class SessionLogoutApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CurrentUserApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)


class DashboardApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = get_project_queryset(request.user)
        assigned_tasks = Task.objects.filter(assigned_to=request.user).select_related('project', 'created_by')
        overdue_tasks = assigned_tasks.filter(
            due_date__lt=timezone.now(),
            status__in=['todo', 'in_progress'],
        )

        data = {
            'project_count': projects.count(),
            'task_counts': {
                'todo': assigned_tasks.filter(status='todo').count(),
                'in_progress': assigned_tasks.filter(status='in_progress').count(),
                'done': assigned_tasks.filter(status='done').count(),
                'overdue': overdue_tasks.count(),
            },
            'recent_projects': ProjectSerializer(projects[:5], many=True).data,
            'recent_assigned_tasks': TaskSerializer(assigned_tasks[:5], many=True).data,
        }
        return Response(data)


class ProjectListCreateApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = get_project_queryset(request.user)
        return Response(ProjectSerializer(projects, many=True).data)

    def post(self, request):
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = serializer.save(owner=request.user)
        ProjectMember.objects.get_or_create(user=request.user, project=project, defaults={'role': 'admin'})
        return Response(ProjectSerializer(project).data, status=status.HTTP_201_CREATED)


class ProjectDetailApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(get_project_queryset(request.user), pk=pk)

    def get(self, request, pk):
        project = self.get_object(request, pk)
        return Response(ProjectSerializer(project).data)

    def put(self, request, pk):
        project = self.get_object(request, pk)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can edit this project.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProjectSerializer(project, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        project = self.get_object(request, pk)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can edit this project.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProjectSerializer(project, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        project = self.get_object(request, pk)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can delete this project.'}, status=status.HTTP_403_FORBIDDEN)

        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectMembersApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get_project(self, request, project_id):
        return get_object_or_404(get_project_queryset(request.user), pk=project_id)

    def get(self, request, project_id):
        project = self.get_project(request, project_id)
        memberships = project.projectmember_set.select_related('user').order_by('user__email')
        return Response(ProjectMemberSerializer(memberships, many=True).data)

    def post(self, request, project_id):
        project = self.get_project(request, project_id)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can add members.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProjectMemberWriteSerializer(data=request.data, context={'project': project})
        serializer.is_valid(raise_exception=True)
        membership = ProjectMember.objects.create(project=project, **serializer.validated_data)
        return Response(ProjectMemberSerializer(membership).data, status=status.HTTP_201_CREATED)


class ProjectMemberDetailApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get_membership(self, request, project_id, member_id):
        project = get_object_or_404(get_project_queryset(request.user), pk=project_id)
        membership = get_object_or_404(
            ProjectMember.objects.select_related('user', 'project'),
            project=project,
            user_id=member_id,
        )
        return project, membership

    def patch(self, request, project_id, member_id):
        project, membership = self.get_membership(request, project_id, member_id)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can update member roles.'}, status=status.HTTP_403_FORBIDDEN)
        if membership.user_id == project.owner_id:
            return Response({'detail': 'The project owner role cannot be changed here.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ProjectMemberRoleSerializer(membership, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(ProjectMemberSerializer(membership).data)

    def delete(self, request, project_id, member_id):
        project, membership = self.get_membership(request, project_id, member_id)
        if not is_project_admin(request.user, project):
            return Response({'detail': 'Only project admins can remove members.'}, status=status.HTTP_403_FORBIDDEN)
        if membership.user_id == project.owner_id:
            return Response({'detail': 'Cannot remove the project owner.'}, status=status.HTTP_400_BAD_REQUEST)

        membership.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListCreateApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tasks = get_task_queryset(request.user)
        project_id = request.query_params.get('project')
        status_filter = request.query_params.get('status')
        assigned_to = request.query_params.get('assigned_to')

        if project_id:
            tasks = tasks.filter(project_id=project_id)
        if status_filter:
            tasks = tasks.filter(status=status_filter)
        if assigned_to:
            tasks = tasks.filter(assigned_to_id=assigned_to)

        return Response(TaskSerializer(tasks, many=True).data)

    def post(self, request):
        serializer = TaskSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        task = serializer.save()
        return Response(TaskDetailSerializer(task).data, status=status.HTTP_201_CREATED)


class TaskDetailApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(get_task_queryset(request.user), pk=pk)

    def get(self, request, pk):
        task = self.get_object(request, pk)
        return Response(TaskDetailSerializer(task).data)

    def put(self, request, pk):
        task = self.get_object(request, pk)
        if not can_edit_task(request.user, task):
            return Response(
                {'detail': 'Only project admins or the task creator can edit this task.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = TaskSerializer(task, data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(TaskDetailSerializer(task).data)

    def patch(self, request, pk):
        task = self.get_object(request, pk)
        if not can_edit_task(request.user, task):
            return Response(
                {'detail': 'Only project admins or the task creator can edit this task.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = TaskSerializer(task, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(TaskDetailSerializer(task).data)

    def delete(self, request, pk):
        task = self.get_object(request, pk)
        if not is_project_admin(request.user, task.project):
            return Response({'detail': 'Only project admins can delete tasks.'}, status=status.HTTP_403_FORBIDDEN)

        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskStatusApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, task_id):
        task = self.get_task(request, task_id)
        new_status = request.data.get('status') or request.POST.get('status')

        if not can_update_task_status(request.user, task):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        if new_status not in dict(Task.STATUS_CHOICES):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

        task.status = new_status
        task.save(update_fields=['status', 'updated_at'])
        return Response({'success': True, 'status': task.get_status_display()})

    def get_task(self, request, task_id):
        return get_object_or_404(get_task_queryset(request.user), pk=task_id)

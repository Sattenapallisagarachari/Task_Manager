from django.urls import path
from . import api_views, views

urlpatterns = [
    # Auth URLs
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Projects
    path('projects/', views.projects_list, name='projects'),
    path('projects/create/', views.create_project, name='create_project'),
    path('projects/<int:project_id>/', views.project_detail, name='project_detail'),
    path('projects/<int:project_id>/edit/', views.edit_project, name='edit_project'),
    path('projects/<int:project_id>/members/add/', views.add_member, name='add_member'),
    path('projects/<int:project_id>/members/<int:member_id>/remove/', views.remove_member, name='remove_member'),
    
    # Tasks
    path('tasks/', views.tasks_kanban, name='tasks_kanban'),
    path('projects/<int:project_id>/tasks/create/', views.create_task, name='create_task'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>/edit/', views.edit_task, name='edit_task'),
    path('tasks/<int:task_id>/delete/', views.delete_task, name='delete_task'),
    
    # API endpoints
    path('api/auth/login/', api_views.SessionLoginApiView.as_view(), name='api_login'),
    path('api/auth/logout/', api_views.SessionLogoutApiView.as_view(), name='api_logout'),
    path('api/auth/me/', api_views.CurrentUserApiView.as_view(), name='api_me'),
    path('api/dashboard/', api_views.DashboardApiView.as_view(), name='api_dashboard'),
    path('api/projects/', api_views.ProjectListCreateApiView.as_view(), name='api_projects'),
    path('api/projects/<int:pk>/', api_views.ProjectDetailApiView.as_view(), name='api_project_detail'),
    path('api/projects/<int:project_id>/members/', api_views.ProjectMembersApiView.as_view(), name='api_project_members'),
    path('api/projects/<int:project_id>/members/<int:member_id>/', api_views.ProjectMemberDetailApiView.as_view(), name='api_project_member_detail'),
    path('api/tasks/', api_views.TaskListCreateApiView.as_view(), name='api_tasks'),
    path('api/tasks/<int:pk>/', api_views.TaskDetailApiView.as_view(), name='api_task_detail'),
    path('api/tasks/<int:task_id>/status/', api_views.TaskStatusApiView.as_view(), name='update_task_status'),
]

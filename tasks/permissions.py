from .models import ProjectMember


def is_project_owner(user, project):
    return user.is_authenticated and project.owner_id == user.id


def is_project_member(user, project):
    return user.is_authenticated and (
        is_project_owner(user, project)
        or project.members.filter(id=user.id).exists()
    )


def is_project_admin(user, project):
    return user.is_authenticated and (
        is_project_owner(user, project)
        or ProjectMember.objects.filter(project=project, user=user, role='admin').exists()
    )


def can_edit_task(user, task):
    return user.is_authenticated and (
        is_project_admin(user, task.project)
        or task.created_by_id == user.id
    )


def can_update_task_status(user, task):
    return user.is_authenticated and (
        is_project_admin(user, task.project)
        or task.assigned_to_id == user.id
    )

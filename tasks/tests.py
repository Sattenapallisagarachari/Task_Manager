from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .forms import SignUpForm
from .models import Project, ProjectMember, Task


class ProjectAccessTestCase(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='pass12345',
        )
        self.project_admin = User.objects.create_user(
            username='projectadmin',
            email='projectadmin@example.com',
            password='pass12345',
        )
        self.assignee = User.objects.create_user(
            username='assignee',
            email='assignee@example.com',
            password='pass12345',
        )
        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='pass12345',
        )
        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='pass12345',
        )

        self.project = Project.objects.create(
            name='Website Redesign',
            description='Test project',
            owner=self.owner,
        )

        ProjectMember.objects.create(user=self.owner, project=self.project, role='admin')
        ProjectMember.objects.create(user=self.project_admin, project=self.project, role='admin')
        ProjectMember.objects.create(user=self.assignee, project=self.project, role='member')
        ProjectMember.objects.create(user=self.member, project=self.project, role='member')

        self.task = Task.objects.create(
            title='Update landing page',
            description='Refresh homepage content',
            project=self.project,
            assigned_to=self.assignee,
            created_by=self.owner,
            status='todo',
        )

        self.member_task = Task.objects.create(
            title='Write release notes',
            description='Prepare internal notes',
            project=self.project,
            assigned_to=self.member,
            created_by=self.member,
            status='todo',
        )


class TaskStatusPermissionTests(ProjectAccessTestCase):
    def test_owner_can_update_task_status(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('update_task_status', args=[self.task.id]),
            {'status': 'done'},
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.task.status, 'done')

    def test_project_admin_member_can_update_task_status(self):
        self.client.force_login(self.project_admin)

        response = self.client.post(
            reverse('update_task_status', args=[self.task.id]),
            {'status': 'in_progress'},
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.task.status, 'in_progress')

    def test_assigned_member_can_update_task_status(self):
        self.client.force_login(self.assignee)

        response = self.client.post(
            reverse('update_task_status', args=[self.task.id]),
            {'status': 'done'},
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.task.status, 'done')

    def test_non_assigned_member_cannot_update_task_status(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse('update_task_status', args=[self.task.id]),
            {'status': 'done'},
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.task.status, 'todo')

    def test_outsider_cannot_update_task_status(self):
        self.client.force_login(self.outsider)

        response = self.client.post(
            reverse('update_task_status', args=[self.task.id]),
            {'status': 'done'},
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.task.status, 'todo')

    def test_task_detail_hides_status_dropdown_for_non_assigned_member(self):
        self.client.force_login(self.member)

        response = self.client.get(reverse('task_detail', args=[self.task.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, '<select id="statusSelect"', html=False)
        self.assertContains(
            response,
            'Only a project admin or the assigned member can update the status.',
        )

    def test_task_detail_shows_status_dropdown_for_admin_role_member(self):
        self.client.force_login(self.project_admin)

        response = self.client.get(reverse('task_detail', args=[self.task.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<select id="statusSelect"', html=False)

    def test_task_detail_shows_status_dropdown_for_assigned_member(self):
        self.client.force_login(self.assignee)

        response = self.client.get(reverse('task_detail', args=[self.task.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<select id="statusSelect"', html=False)

    def test_kanban_task_card_links_to_real_task_detail_url(self):
        self.client.force_login(self.assignee)

        response = self.client.get(reverse('tasks_kanban'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'href="/tasks/{self.task.id}/"', html=False)
        self.assertNotContains(response, '/tasks/{task_id}/', html=False)

    def test_kanban_marks_movable_and_locked_cards(self):
        self.client.force_login(self.member)

        response = self.client.get(reverse('tasks_kanban'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'data-task-id="{self.member_task.id}"',
            html=False,
        )
        self.assertContains(response, 'data-can-move="true"', html=False)
        self.assertContains(
            response,
            f'data-task-id="{self.task.id}"',
            html=False,
        )
        self.assertContains(response, 'data-can-move="false"', html=False)


class TaskManagementPermissionTests(ProjectAccessTestCase):
    def test_non_creator_member_cannot_edit_someone_elses_task(self):
        self.client.force_login(self.member)

        response = self.client.get(reverse('edit_task', args=[self.task.id]))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('task_detail', args=[self.task.id]))

    def test_task_creator_member_can_edit_own_task(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse('edit_task', args=[self.member_task.id]),
            {
                'title': 'Write release notes v2',
                'description': 'Updated copy',
                'assigned_to': self.member.id,
                'status': 'in_progress',
                'priority': 'high',
                'due_date': '',
            },
        )

        self.member_task.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.member_task.title, 'Write release notes v2')
        self.assertEqual(self.member_task.priority, 'high')

    def test_project_admin_can_edit_any_task(self):
        self.client.force_login(self.project_admin)

        response = self.client.post(
            reverse('edit_task', args=[self.task.id]),
            {
                'title': 'Update landing page copy',
                'description': 'Admin edit',
                'assigned_to': self.assignee.id,
                'status': 'in_progress',
                'priority': 'medium',
                'due_date': '',
            },
        )

        self.task.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.task.title, 'Update landing page copy')
        self.assertEqual(self.task.status, 'in_progress')

    def test_admin_cannot_assign_task_to_outsider_on_create(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('create_task', args=[self.project.id]),
            {
                'title': 'Outsider Task',
                'description': 'Should fail',
                'assigned_to': self.outsider.id,
                'status': 'todo',
                'priority': 'medium',
                'due_date': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(title='Outsider Task').exists())

    def test_member_cannot_assign_task_to_other_member_on_create(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse('create_task', args=[self.project.id]),
            {
                'title': 'Hijack Assignment',
                'description': 'Should fail',
                'assigned_to': self.assignee.id,
                'status': 'todo',
                'priority': 'medium',
                'due_date': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(title='Hijack Assignment').exists())

    def test_member_can_create_task_for_self(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse('create_task', args=[self.project.id]),
            {
                'title': 'My Own Task',
                'description': 'Valid member task',
                'assigned_to': self.member.id,
                'status': 'todo',
                'priority': 'medium',
                'due_date': '',
            },
        )

        created_task = Task.objects.get(title='My Own Task')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(created_task.assigned_to, self.member)
        self.assertEqual(created_task.created_by, self.member)


class SignupValidationTests(TestCase):
    def test_signup_form_creates_internal_username_from_email(self):
        form = SignUpForm(
            data={
                'email': 'newuser@example.com',
                'first_name': 'New',
                'last_name': 'User',
                'password': 'strongpass123',
                'password_confirm': 'strongpass123',
                'user_type': 'creator',
            }
        )

        self.assertTrue(form.is_valid())
        user = form.save()
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertEqual(user.username, 'newuser')

    def test_web_login_accepts_email(self):
        User.objects.create_user(
            username='emaillogin',
            email='emaillogin@example.com',
            password='pass12345',
        )

        response = self.client.post(
            reverse('login'),
            {'email': 'emaillogin@example.com', 'password': 'pass12345'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('dashboard'))

    def test_weak_password_rejected_by_signup_form(self):
        form = SignUpForm(
            data={
                'email': 'weak@example.com',
                'first_name': 'Weak',
                'last_name': 'Pass',
                'password': '123',
                'password_confirm': '123',
                'user_type': 'creator',
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_duplicate_email_rejected_by_signup_form(self):
        User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='pass12345',
        )

        form = SignUpForm(
            data={
                'email': 'existing@example.com',
                'first_name': 'Another',
                'last_name': 'User',
                'password': 'pass12345',
                'password_confirm': 'pass12345',
                'user_type': 'creator',
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


class ApiEndpointTests(ProjectAccessTestCase):
    def setUp(self):
        super().setUp()
        self.api_client = APIClient()

    def test_api_login_accepts_email(self):
        response = self.api_client.post(
            reverse('api_login'),
            {'email': self.owner.email, 'password': 'pass12345'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['email'], self.owner.email)

    def test_project_admin_can_update_project_via_api(self):
        self.api_client.force_authenticate(self.project_admin)

        response = self.api_client.patch(
            reverse('api_project_detail', args=[self.project.id]),
            {'description': 'Updated through API'},
            format='json',
        )

        self.project.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.project.description, 'Updated through API')

    def test_member_cannot_add_project_member_via_api(self):
        self.api_client.force_authenticate(self.member)

        response = self.api_client.post(
            reverse('api_project_members', args=[self.project.id]),
            {'user_id': self.outsider.id, 'role': 'member'},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            ProjectMember.objects.filter(project=self.project, user=self.outsider).exists()
        )

    def test_admin_can_add_project_member_via_api(self):
        self.api_client.force_authenticate(self.owner)

        response = self.api_client.post(
            reverse('api_project_members', args=[self.project.id]),
            {'user_id': self.outsider.id, 'role': 'member'},
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            ProjectMember.objects.filter(project=self.project, user=self.outsider).exists()
        )

    def test_api_tasks_reject_outsider_assignee(self):
        self.api_client.force_authenticate(self.owner)

        response = self.api_client.post(
            reverse('api_tasks'),
            {
                'title': 'API outsider task',
                'description': 'Should fail',
                'project': self.project.id,
                'assigned_to': self.outsider.id,
                'status': 'todo',
                'priority': 'medium',
                'due_date': None,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Task.objects.filter(title='API outsider task').exists())

    def test_api_dashboard_returns_expected_shape(self):
        self.api_client.force_authenticate(self.assignee)

        response = self.api_client.get(reverse('api_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertIn('project_count', response.data)
        self.assertIn('task_counts', response.data)
        self.assertIn('recent_assigned_tasks', response.data)

    def test_api_task_patch_requires_admin_or_creator(self):
        self.api_client.force_authenticate(self.assignee)

        response = self.api_client.patch(
            reverse('api_task_detail', args=[self.task.id]),
            {'title': 'Assignee cannot rename'},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Update landing page')

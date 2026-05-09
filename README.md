# Task Manager - Team Collaboration Platform

A full-stack Django web app for team project management. Users can sign up and log in with email, create projects, add team members, assign tasks, and track progress with Admin/Member role-based access.

## Features

- Email-based signup and login
- Project creation and team management
- Admin/Member role-based access control
- Task creation, assignment, priority, due dates, and status tracking
- Dashboard with task status counts and overdue tasks
- Kanban-style task board
- Task comments for collaboration
- REST APIs for auth, dashboard, projects, members, and tasks
- Responsive UI with Bootstrap
- Railway-ready deployment configuration

## Tech Stack

- Python 3.8+
- Django 4.2
- Django REST Framework
- SQLite for local development
- PostgreSQL for production on Railway
- WhiteNoise for static files
- Gunicorn for production serving

## Local Setup

1. Clone the repository:

```bash
git clone <your-repo-url>
cd Task-Manager
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

5. Run migrations:

```bash
python manage.py migrate
```

6. Start the development server:

```bash
python manage.py runserver
```

Open `http://localhost:8000` in your browser.

## Authentication

Users sign up and log in with their email address and password. The app still creates an internal Django username automatically from the email address because Django's default `User` model requires a username field.

## Role-Based Access

### Admin

- Create and edit projects
- Add and remove team members
- Assign member roles
- Create, edit, and delete tasks
- Update any task status in the project

### Member

- View assigned projects
- Create tasks
- Assign tasks to themselves
- Update status for tasks assigned to them
- View and comment on project tasks

## REST API Routes

### Auth

- `POST /api/auth/login/` - Log in with `email` and `password`
- `POST /api/auth/logout/` - Log out
- `GET /api/auth/me/` - Get current authenticated user

### Dashboard

- `GET /api/dashboard/` - Dashboard summary with project count, task counts, overdue count, recent projects, and recent assigned tasks

### Projects

- `GET /api/projects/` - List accessible projects
- `POST /api/projects/` - Create project
- `GET /api/projects/<id>/` - Project detail
- `PATCH /api/projects/<id>/` - Update project as project admin
- `DELETE /api/projects/<id>/` - Delete project as project admin

### Members

- `GET /api/projects/<id>/members/` - List project members
- `POST /api/projects/<id>/members/` - Add project member as project admin
- `PATCH /api/projects/<id>/members/<member_id>/` - Update member role as project admin
- `DELETE /api/projects/<id>/members/<member_id>/` - Remove member as project admin

### Tasks

- `GET /api/tasks/` - List accessible tasks
- `POST /api/tasks/` - Create task
- `GET /api/tasks/<id>/` - Task detail
- `PATCH /api/tasks/<id>/` - Update task as project admin or task creator
- `DELETE /api/tasks/<id>/` - Delete task as project admin
- `POST /api/tasks/<id>/status/` - Update status as project admin or assigned member

## Database Models

- `Project`: name, description, owner, members, timestamps
- `ProjectMember`: user, project, role, joined date
- `Task`: title, description, project, assignee, creator, status, priority, due date, timestamps
- `TaskComment`: task, user, content, timestamps

## Railway Deployment

1. Push the project to GitHub.

2. Create a Railway project from the GitHub repository.

3. Add a PostgreSQL service in Railway.

4. Configure Railway environment variables:

```env
SECRET_KEY=your-production-secret-key
DEBUG=False
ALLOWED_HOSTS=your-app.railway.app
DATABASE_URL=<set automatically by Railway PostgreSQL>
```

5. Railway uses the included `Procfile`:

```Procfile
web: gunicorn taskmanager.wsgi
release: python manage.py migrate
```

6. Deploy from Railway and open the generated live URL.

## Usage

1. Sign up with email and password.
2. Create a project as an Admin.
3. Add existing users as project members by email address.
4. Create tasks, assign members, set priorities and due dates.
5. Track progress from the dashboard or task board.

## Submission Checklist

- Live Railway URL: pending
- GitHub repository URL: pending
- Demo video: pending
- README: included

## Useful Commands

```bash
python manage.py test
python manage.py check
python manage.py collectstatic --noinput
```

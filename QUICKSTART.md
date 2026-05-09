# Quick Start Guide

## Local Development Setup

### Prerequisites
- Python 3.8+
- pip
- virtualenv

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create .env file
```bash
cp .env.example .env
```

### 4. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Admin Account)
```bash
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

Visit: **http://localhost:8000**

## Admin Panel
- URL: http://localhost:8000/admin
- Username: (created during superuser setup)
- Password: (created during superuser setup)

## Features to Test

### 1. User Registration & Login
- Click "Sign up" to create a new account
- Login with credentials

### 2. Create a Project
- Click "New Project" on dashboard
- Add project name and description
- View all projects

### 3. Add Team Members
- Go to project details
- Click "Add Member"
- Enter username and select role (Admin/Member)

### 4. Create Tasks
- Inside a project, click "New Task"
- Fill in task details (title, description, assignee, priority, due date)
- View task details and add comments

### 5. Task Status Tracking
- Update task status from "To Do" → "In Progress" → "Done"
- View overdue tasks on dashboard
- Track task progress

## Deployment to Railway

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git push origin main
```

### Step 2: Connect Railway
1. Go to https://railway.app
2. Sign in or create account
3. Click "New Project" → "Deploy from GitHub"
4. Select your repository

### Step 3: Configure Environment
In Railway dashboard → Variables:
```
SECRET_KEY=<generate-a-random-key>
DEBUG=False
ALLOWED_HOSTS=your-app.railway.app
```

### Step 4: Add PostgreSQL Database
1. Click "Add Service"
2. Select "PostgreSQL"
3. Railway will automatically set DATABASE_URL

### Step 5: Deploy
- Push code to GitHub
- Railway auto-deploys on push
- Check "Deployments" tab for status

### Step 6: Run Migrations on Railway
```bash
railway run python manage.py migrate
```

## API Endpoints

### Authentication
- `POST /signup/` - Register new user
- `POST /login/` - Login user  
- `POST /logout/` - Logout

### Projects
- `GET /projects/` - List projects
- `GET /projects/<id>/` - Project details
- `POST /projects/create/` - Create project
- `POST /projects/<id>/edit/` - Edit project

### Tasks
- `GET /tasks/<id>/` - Task details
- `POST /tasks/<id>/edit/` - Update task
- `POST /api/tasks/<id>/status/` - Change task status

## Database Schema

### User (Django built-in)
- username, email, password, first_name, last_name

### Project
- name, description, owner (FK User), created_at, updated_at

### ProjectMember
- user (FK User), project (FK Project), role (admin/member), joined_at

### Task
- title, description, project (FK), assigned_to (FK User), created_by (FK User)
- status (todo/in_progress/done/overdue), priority (low/medium/high)
- due_date, created_at, updated_at

### TaskComment
- task (FK Task), user (FK User), content, created_at, updated_at

## Troubleshooting

### Database Issues
```bash
python manage.py migrate --fake-initial
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

### Port Already in Use
```bash
python manage.py runserver 8001
```

### Reset Database
```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

## Demo Video Outline (2-5 min)

1. **Intro** (15 sec)
   - Show the dashboard
   - Highlight key stats

2. **User Authentication** (20 sec)
   - Show signup page
   - Show login flow

3. **Project Management** (30 sec)
   - Create a new project
   - Add team members

4. **Task Management** (60 sec)
   - Create a task
   - Assign task to member
   - Show task details page
   - Update task status
   - Add comments

5. **Dashboard & Tracking** (30 sec)
   - Show overdue tasks alert
   - Show project overview
   - Show task statistics

6. **Deployment** (30 sec)
   - Show Railway deployment
   - Access live URL
   - Show everything working live

Total: ~3-4 minutes

## Support & Help

For issues:
1. Check Django logs: `python manage.py runserver`
2. Check database: `python manage.py dbshell`
3. Check migrations: `python manage.py showmigrations`

---

**Ready to deploy!** 🚀

# GitHub Deployment Guide

## Prerequisites
- GitHub account
- Railway account (https://railway.app)
- Git installed

## Step 1: Initialize Git Repository

```bash
cd Task-Manager
git init
git add .
git commit -m "Initial commit: Django Task Manager application"
```

## Step 2: Create GitHub Repository

1. Go to https://github.com/new
2. Create repository name: `Task-Manager`
3. Don't initialize with README (we already have one)
4. Click "Create repository"

## Step 3: Push to GitHub

```bash
git remote add origin https://github.com/YOUR_USERNAME/Task-Manager.git
git branch -M main
git push -u origin main
```

## Step 4: Deploy on Railway

### Option A: Using Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Connect to your GitHub repo
railway link

# Deploy
railway up
```

### Option B: Using Railway Dashboard

1. Go to https://railway.app
2. Click "New Project"
3. Select "Deploy from GitHub"
4. Authorize GitHub access
5. Select `Task-Manager` repository
6. Click "Deploy"

## Step 5: Configure Environment Variables

In Railway Dashboard:

1. Go to your project
2. Click on the service (Python)
3. Go to "Variables" tab
4. Add these variables:

```
SECRET_KEY=your-secret-key-here-use-django-insecure-or-generate-new
DEBUG=False
ALLOWED_HOSTS=your-app.railway.app
PYTHONUNBUFFERED=1
```

## Step 6: Add PostgreSQL Database

In Railway Dashboard:

1. Click "Add Service"
2. Select "PostgreSQL"
3. Railway automatically creates `DATABASE_URL` variable
4. The app will use this automatically

## Step 7: Run Initial Migrations

```bash
railway run python manage.py migrate
railway run python manage.py createsuperuser
```

Or through Railway Dashboard:
1. Open "Deploy" tab
2. Find your deployment
3. Click terminal icon
4. Run above commands

## Step 8: Access Your App

Your app will be live at: `https://your-app.railway.app`

Check the deployment logs:
1. Go to "Deployments" tab
2. Select latest deployment
3. View logs to verify it's working

## Setting Custom Domain (Optional)

1. In Railway → Project Settings
2. Go to "Domains"
3. Add custom domain
4. Configure DNS records as shown

## Environment Variables for Production

```
SECRET_KEY=<generate-new-key>
DEBUG=False
ALLOWED_HOSTS=your-domain.railway.app,your-custom-domain.com
DATABASE_URL=<automatically-set-by-railway>
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

## Monitoring & Logs

View logs in Railway:
- Deployments tab shows build logs
- Logs tab shows runtime logs
- Metrics tab shows CPU, memory, bandwidth

## Auto-Deployment from GitHub

Railway automatically deploys when you push to main branch:

```bash
git add .
git commit -m "Update: new feature"
git push origin main
# Railway will automatically deploy!
```

## Rollback to Previous Version

In Railway Dashboard:
1. Go to "Deployments" tab
2. Find previous version
3. Click "Redeploy"

## Database Backups

PostgreSQL on Railway:
- Automatic daily backups
- 7-day retention
- Manual backups available in dashboard

## Troubleshooting

### Build fails
Check build logs in Railway dashboard:
- Ensure all dependencies in requirements.txt
- Check for Python version compatibility
- Verify no secrets are in code

### App crashes
Check runtime logs:
- Database connection issues
- Missing environment variables
- Python errors

### Static files not loading
Run from Railway terminal:
```bash
railway run python manage.py collectstatic --noinput
```

### Database issues
Reset database:
```bash
railway run python manage.py migrate --fake-initial
railway run python manage.py migrate
```

## Cost Estimation

Railway pricing:
- Free tier: $5/month credit
- Database: $8/month for PostgreSQL
- Web service: ~$5-10/month for small app

Total: Usually within free tier or $5-15/month

---

**Your app is now live! 🎉**

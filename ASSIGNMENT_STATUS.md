# Assignment Status

This file separates what is already implemented in the codebase from the submission steps that still need real external links.

## Implemented in Repo

- Authentication: signup, login, logout
- Project management: create, edit, member management
- Role-based access: project admins vs members
- Task management: create, edit, assign, delete, status tracking
- Dashboard: project counts, task counts, overdue tracking
- Database: Django models with SQL-backed relationships
- REST API: auth, dashboard, projects, members, tasks, task status
- Railway deployment config: `Procfile`, `gunicorn`, `whitenoise`, `dj-database-url`
- Automated verification: Django checks plus 23 passing tests

## Fixed During This Pass

- Project admin members now have real admin permissions instead of owner-only behavior.
- Task status updates now allow project admins and assigned members.
- Task editing is restricted to project admins or the task creator.
- Task assignment is validated server-side so outsiders cannot be assigned.
- Signup now enforces password validation and duplicate-email validation.
- The app now exposes a broader REST API surface instead of a single AJAX endpoint.

## Still External To The Repo

- Live Railway URL
- Published GitHub repository URL
- Recorded 2-5 minute demo video

## Submission Checklist

- [x] Authentication
- [x] Project and team management
- [x] Task creation, assignment, and status tracking
- [x] Dashboard
- [x] Database with relationships
- [x] Role-based access control
- [x] REST APIs
- [x] README
- [ ] Live Railway deployment URL
- [ ] GitHub repository URL
- [ ] Demo video link

## Final Notes

The codebase is assignment-ready from an implementation standpoint.

The remaining steps are publication steps, not coding gaps:

1. Push the project to GitHub.
2. Deploy it on Railway and verify the live app.
3. Record the demo video.
4. Add the real links to your submission.

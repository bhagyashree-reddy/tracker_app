# Deployment Instructions

This document explains how to deploy the tracker application to a free
hosting service. It is a companion to the `README.md`, which focuses on
local development.

## Dependencies

Make sure you have the trimmed `requirements.txt` at the project root.
Install with:

```bash
pip install -r requirements.txt
```

You can regenerate the requirements file from your virtual environment by
running:

```bash
pip freeze > requirements.txt
```

## Procfile

A `Procfile` has been added for compatibility with Heroku‑style platforms
(the line is simply: `web: uvicorn app.main:app --host 0.0.0.0 --port
$PORT`).

## Environment variables

The app reads configuration from environment variables via `os.getenv`.
The following are relevant:

- `ENABLE_REMINDERS` – set to `true` / `1` to enable the background
  scheduler defined in `app/reminders.py`.
- SMTP configuration (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`,
  `FROM_EMAIL`) if you need email reminders.

These can be stored in a `.env` file locally; on a hosting service set
them via the provider's dashboard or CLI.

## Deployment Platforms

### Render

1. Create a GitHub/Bitbucket repo and push the code.
2. In the Render dashboard, create a **Web Service** linked to the repo.
3. Use the build/start commands:
   ```sh
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
4. Set environment variables as needed.
5. Deploy; Render will give you a public URL.

> Note: Render offers a small persistent disk at `/data`. Move `tracker.db`
> there or switch to Postgres if you want data to survive restarts.

### PythonAnywhere

1. Upload or clone the project into your account.
2. Create a virtual environment:
   ```bash
   mkvirtualenv tracker_app --python=python3.11
   pip install -r requirements.txt
   ```
3. In the **Web** tab choose "Manual configuration" and edit the WSGI file:
   ```python
   import sys, os
   path = '/home/yourusername/tracker_app'
   if path not in sys.path:
       sys.path.append(path)
   os.environ.setdefault('PYTHONPATH', path)
   from app.main import app as application
   ```
4. Ensure `tracker.db` exists; the filesystem persists on free plans.
5. Add any environment variables via Bash or the WSGI file.
6. Reload the app and visit your PythonAnywhere URL.

### Other options

- **Heroku**: the `Procfile` is sufficient—push the repo to a Heroku
  Git remote and deploy.
- **Fly.io**: create a simple `fly.toml` and `Dockerfile` to build an image.
- **Railway**, **Replit**, etc.; all follow similar Git-based workflows.

## Database considerations

This project uses SQLite by default (`tracker.db`). Most free hosts
provide ephemeral or limited storage, so for any serious use you should
migrate to a hosted database such as Postgres.  For example, Render and
Railway both offer free Postgres add‑ons.

## Final notes

Once deployed, register a user and try creating checklist entries.  Files
and environment settings can be changed without code changes, so you can
iterate freely.

Happy tracking!
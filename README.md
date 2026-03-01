# Tracker App

A simple FastAPI-based daily health and career tracker using SQLite and
Jinja2 templates.  Users can log habits, view history and weekly analytics.

## Development

To work on the project locally, create a virtual environment and install
dependencies:

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
```

You can update the requirements file whenever packages change by running:

```bash
pip freeze > requirements.txt
```

Start the server in reload mode:

```bash
uvicorn app.main:app --reload
```

Optionally create a `.env` file with environment variables such as
`ENABLE_REMINDERS=true`.


## Free hosting options

You can deploy this app on a free tier hosting provider that supports
Python and FastAPI.  Below are two popular choices; pick whichever
matches your preference.

### 1. Render (recommended)

1. Create a [Render account](https://render.com) and connect your GitHub/Bitbucket.
2. Push the project to a repository.
3. In Render, create a **Web Service** and select your repository.
4. Use these build/start commands (Render may prefill them):

   ```sh
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

5. Set any environment variables you need in the Render dashboard:
   - `ENABLE_REMINDERS` = `true` if you want the server scheduler running.
   - SMTP-related vars (`SMTP_HOST`, `SMTP_PORT`, etc.) if you plan to
     send emails.

6. (Optional) Render gives you a persistent `/data` disk.  Move
   `tracker.db` there or switch to Postgres for better durability.

7. Deploy – Render will allocate a free instance and give you a URL.

### 2. PythonAnywhere

1. Sign up for a free account at [pythonanywhere.com](https://www.pythonanywhere.com).
2. Upload the project or clone your GitHub repo.
3. Create a virtualenv and install dependencies:
   ```bash
   mkvirtualenv tracker_app --python=python3.11
   pip install -r requirements.txt
   ```
4. In the **Web** tab, create a new web app using the "Manual configuration" option.
5. Point the WSGI configuration to `app/main.py`:
   ```python
   import sys
   path = '/home/yourusername/tracker_app'
   if path not in sys.path:
       sys.path.append(path)
   from app.main import app as application
   ```
6. In the **Files** section, ensure `tracker.db` exists; the filesystem
   on PythonAnywhere persists across restarts for free accounts.
7. Add any environment variables using the **Bash console** or in
   your WSGI file using `os.environ[...]`.
8. Reload the web app; you should now be live at `yourusername.pythonanywhere.com`.

### 3. Other services

- **Fly.io** – deploy with a simple `fly.toml` and `Dockerfile`.
- **Railway.app** – similar to Render with a free PostgreSQL add-on.
- **Replit** – quick prototype but storage is ephemeral.

## Notes

- The app currently uses SQLite (`tracker.db`).  For production you'll
  eventually want a proper database (Postgres, MySQL) since many hosts
  either don't persist or reset the filesystem.
- A `Procfile` has been added for compatibility with Heroku-like
  platforms; the start command uses `$PORT` which all services export.
- The scheduler in `app/reminders.py` will **not** run unless you set
  `ENABLE_REMINDERS=true` in the environment.

Enjoy your free deployment!  Let me know if you want help with a
specific provider or converting the database to Postgres.
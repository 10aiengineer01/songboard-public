# Songboard - Party Requests (Django on Vercel)

Small app: guests submit song requests, the DJ sees a live list with auto refresh via simple JS polling. Backend: Django 5.x as a WSGI app on the Vercel Python runtime. DB: Postgres (Vercel Postgres/Neon) or local SQLite fallback.

## Features
- Public form: title + artist, saved to the DB.
- Protected list: login required; JS polls every 3s.
- Staff-only delete action for requests.
- No external CDN assets (local CSS/JS only).
- Vercel compatible: WSGI callable `app` in `api/wsgi.py`, routing via `vercel.json`.

## Repository layout
- Repo root contains `.gitignore`.
- Django project root is this `songboard/` folder:
```
songboard/
|- manage.py
|- requirements.txt
|- vercel.json
|- .env.example
|- api/
|  |- settings.py
|  |- urls.py
|  |- wsgi.py
|  `- asgi.py
|- songs/
|  |- models.py
|  |- forms.py
|  |- views.py
|  `- migrations/
|- templates/
|  |- base.html
|  |- songs/
|  |  |- submit.html
|  |  |- thanks.html
|  |  |- list.html
|  |  `- _list.html
|  `- registration/
|     `- login.html
`- static/
   |- css/styles.css
   `- js/app.js
```

## Requirements
- Python 3.12+ (tested with 3.13)
- Postgres for production. SQLite fallback is available locally.

## Configuration (Secrets/Env)
- Never commit secrets. Use `.env.example` as a template:
  1. Copy `songboard/.env.example` to `songboard/.env`
  2. Fill in values
- Key variables:
  - `SECRET_KEY`: long random string
  - `DJANGO_DEBUG`: `true` or `false`
  - `DATABASE_URL` (pooled, recommended): `postgres://USER:PASS@HOST:5432/DB?sslmode=require`
  - Optional: `DATABASE_URL_UNPOOLED`, `POSTGRES_URL`
  - `ALLOWED_HOSTS`: `127.0.0.1,localhost,<your-domain>`
  - `CSRF_TRUSTED_ORIGINS`: `http://127.0.0.1,http://localhost,https://<your-domain>`
  - `VERCEL_URL`: set by Vercel in production
  - `SONG_SUBMIT_LIMIT`: max posts per IP in the window (default `5`)
  - `SONG_SUBMIT_WINDOW_SECONDS`: window size in seconds (default `60`)

Note: The app does not auto-load `.env`. Use shell exports or tools like `direnv` locally.

### Example env (PowerShell)
```powershell
$env:SECRET_KEY = "<random>"
$env:DJANGO_DEBUG = "true"
$env:DATABASE_URL = "postgres://USER:PASS@HOST:5432/DB?sslmode=require"
$env:ALLOWED_HOSTS = "127.0.0.1,localhost"
$env:CSRF_TRUSTED_ORIGINS = "http://127.0.0.1,http://localhost"
```

### Example env (macOS/Linux)
```bash
export SECRET_KEY="<random>"
export DJANGO_DEBUG=true
export DATABASE_URL="postgres://USER:PASS@HOST:5432/DB?sslmode=require"
export ALLOWED_HOSTS="127.0.0.1,localhost"
export CSRF_TRUSTED_ORIGINS="http://127.0.0.1,http://localhost"
```

## Local development
1) Setup
```bash
cd songboard
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

2) Migrate
```bash
python manage.py migrate
```

3) (Optional) Create admin user
```bash
python manage.py createsuperuser
```

4) Collect static files (recommended for prod checks)
```bash
python manage.py collectstatic --noinput
```

5) Run
```bash
python manage.py runserver
```

6) Manual checks
- Form: `http://127.0.0.1:8000/`
- Login: `http://127.0.0.1:8000/accounts/login/`
- List (protected): `http://127.0.0.1:8000/songs/`

## Tests
```bash
python manage.py test -v 2
```

## Deploy to Vercel
1) Push the repo (set the Vercel project root to `songboard/`)

2) Import into Vercel
- Vercel detects `vercel.json` and the Python runtime
- The route `"/(.*)" -> "api/wsgi.py"` forwards everything to Django

3) Set env vars in Vercel
- `SECRET_KEY`
- `DATABASE_URL` (pooled)
- Optional: `DATABASE_URL_UNPOOLED`, `POSTGRES_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`

4) Run migrations
```bash
python manage.py migrate
```

5) Collect static files
```bash
python manage.py collectstatic --noinput
```

6) Go live

## Troubleshooting
- 403 CSRF: check `CSRF_TRUSTED_ORIGINS` includes scheme and domain
- 500 DB error: check `DATABASE_URL` and SSL settings
- Missing static files: ensure `collectstatic` ran and `STATIC_ROOT` exists
- Login redirect loop: check cookies, `ALLOWED_HOSTS`, and CSRF origins

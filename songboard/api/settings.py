import os
from pathlib import Path
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure")
DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = ['127.0.0.1', '.vercel.app'] + [
    h for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h
]

_vercel_url = os.environ.get('VERCEL_URL')
CSRF_TRUSTED_ORIGINS = []
if _vercel_url:
    CSRF_TRUSTED_ORIGINS.append(f"https://{_vercel_url}")
CSRF_TRUSTED_ORIGINS += [o for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "whitenoise.runserver_nostatic",
    "songs",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "api.urls"
WSGI_APPLICATION = "api.wsgi.app"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    }
}

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/songs/"
LOGOUT_REDIRECT_URL = "/"

db_url = (
    os.environ.get("DATABASE_URL")
    or os.environ.get("DATABASE_URL_UNPOOLED")
    or os.environ.get("POSTGRES_URL")
    or ""
)
DATABASES = (
    {"default": dj_database_url.parse(db_url, conn_max_age=0, ssl_require=True)}
    if db_url
    else {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
)

# PgBouncer/transaction pooling compatibility
DISABLE_SERVER_SIDE_CURSORS = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Song submission rate limiting ---
SONG_SUBMIT_LIMIT = int(os.environ.get("SONG_SUBMIT_LIMIT", "5"))
SONG_SUBMIT_WINDOW_SECONDS = int(os.environ.get("SONG_SUBMIT_WINDOW_SECONDS", "60"))

# --- Security hardening ---
# Trust HTTPS from reverse proxies (e.g., Vercel)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Clickjacking protection
X_FRAME_OPTIONS = "DENY"

# Conservative defaults; in production (DEBUG=False) enforce strict settings
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"

if not DEBUG:
    # Enforce HTTPS and secure cookies in production
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    # HSTS (be careful on first enable for custom domains)
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

    # Guard against accidental weak/default SECRET_KEY in production
    if not SECRET_KEY or SECRET_KEY == "dev-insecure" or len(SECRET_KEY) < 50:
        raise RuntimeError("SECURITY: SECRET_KEY must be a long, random value in production.")

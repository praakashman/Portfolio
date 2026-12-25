"""Development settings: SQLite on disk, DEBUG on, runserver serves /static/,
local in-memory cache for the contact rate limiter. A throwaway SECRET_KEY is
acceptable here only — production reads one from the environment (prod.py).
"""
import os
from pathlib import Path

from .base import BASE_DIR, resolve_allowed_hosts, resolve_csrf_origins

_on_vercel = bool(os.environ.get("VERCEL"))
DEBUG = os.environ.get("DJANGO_DEBUG", "0" if _on_vercel else "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-not-secret-change-me-in-production")

_hosts = os.environ.get("DJANGO_ALLOWED_HOSTS", "")
ALLOWED_HOSTS = resolve_allowed_hosts(_hosts, include_vercel=_on_vercel) or ["127.0.0.1", "localhost"]

if _on_vercel:
    CSRF_TRUSTED_ORIGINS = resolve_csrf_origins(
        ALLOWED_HOSTS, os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "")
    )
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # Vercel's deployment dir (/var/task) is read-only and db.sqlite3 is gitignored.
        "NAME": Path("/tmp/db.sqlite3") if _on_vercel else BASE_DIR / "db.sqlite3",
    }
}

STATIC_ROOT = os.environ.get("DJANGO_STATIC_ROOT", BASE_DIR / "staticfiles")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "portfolio-dev-cache",
    }
}

# Admin-only single-user project: validators off in dev for fast seeding.
AUTH_PASSWORD_VALIDATORS = []

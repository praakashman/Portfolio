"""Development settings: SQLite on disk, DEBUG on, runserver serves /static/,
local in-memory cache for the contact rate limiter. A throwaway SECRET_KEY is
acceptable here only — production reads one from the environment (prod.py).
"""
import os

from .base import BASE_DIR

DEBUG = True
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-not-secret-change-me-in-production")
_hosts = os.environ.get("DJANGO_ALLOWED_HOSTS", "")
ALLOWED_HOSTS = (
    [h.strip() for h in _hosts.split(",") if h.strip()]
    if _hosts
    else ["127.0.0.1", "localhost"]
)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "portfolio-dev-cache",
    }
}

# Admin-only single-user project: validators off in dev for fast seeding.
AUTH_PASSWORD_VALIDATORS = []

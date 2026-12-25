"""Production settings: fail fast on missing configuration, no debug output,
standard password validators, hardened cookies.

Required environment:
    DJANGO_SECRET_KEY      a real 50+ char secret (raises if absent/placeholder)
    DJANGO_ALLOWED_HOSTS   comma-separated host names (raises if absent)

Optional environment:
    DJANGO_DEBUG=1         (never leave on in production)
    DJANGO_STATIC_ROOT     dir for `manage.py collectstatic` (default ./staticfiles)
    DJANGO_CACHE_URL       "locmem:" (default) or "redis://host:port/0"
    DJANGO_SSL_REDIRECT=1  force https redirects
"""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .base import BASE_DIR, resolve_allowed_hosts, resolve_csrf_origins

_on_vercel = bool(os.environ.get("VERCEL"))
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY or "dev-only" in SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set to a real secret in production "
        "(generate one with `python -c \"from django.core.management.utils import "
        "get_random_secret_key; print(get_random_secret_key())\"`)."
    )

ALLOWED_HOSTS = resolve_allowed_hosts(
    os.environ.get("DJANGO_ALLOWED_HOSTS", ""),
    include_vercel=_on_vercel,
)
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must be set in production.")

CSRF_TRUSTED_ORIGINS = resolve_csrf_origins(
    ALLOWED_HOSTS, os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "")
)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # Vercel's deployment dir (/var/task) is read-only and db.sqlite3 is gitignored.
        "NAME": Path("/tmp/db.sqlite3") if _on_vercel else BASE_DIR / "db.sqlite3",
    }
}

_cache_url = os.environ.get("DJANGO_CACHE_URL", "locmem:")
if _cache_url.startswith("redis:"):
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": _cache_url}}
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "portfolio-prod-cache",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

STATIC_ROOT = os.environ.get("DJANGO_STATIC_ROOT", BASE_DIR / "staticfiles")

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if os.environ.get("DJANGO_SSL_REDIRECT", "0") == "1":
    SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

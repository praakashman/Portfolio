"""Settings shared by every environment: apps, middleware, templates, paths,
and the portfolio-specific knobs. Environment files (dev.py / prod.py) only
override what genuinely differs between them.
"""
from importlib.util import find_spec
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def resolve_allowed_hosts(raw_hosts="", include_vercel=False):
    """Parse DJANGO_ALLOWED_HOSTS cleanly (strip scheme/path, convert *. to .)
    and append Vercel hosts when running on Vercel."""
    hosts = []
    for item in (raw_hosts or "").split(","):
        h = item.strip()
        if not h:
            continue
        if h.startswith(("https://", "http://")):
            h = h.split("://", 1)[1]
        h = h.split("/", 1)[0].strip()
        if h.startswith("*."):
            h = h[1:]  # Django wildcard subdomains use ".example.com", not "*.example.com"
        if h and h not in hosts:
            hosts.append(h)

    if include_vercel:
        if ".vercel.app" not in hosts:
            hosts.append(".vercel.app")
        for key in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
            val = os.environ.get(key, "").strip()
            if val.startswith(("https://", "http://")):
                val = val.split("://", 1)[1]
            val = val.split("/", 1)[0].strip()
            if val and val not in hosts:
                hosts.append(val)
    return hosts


def resolve_csrf_origins(allowed_hosts, raw_origins=""):
    if raw_origins:
        return [o.strip() for o in raw_origins.split(",") if o.strip()]
    return [
        f"https://*{h}" if h.startswith(".") else f"https://{h}"
        for h in allowed_hosts
        if h not in ("*", "127.0.0.1", "localhost")
    ]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # project apps — content layer and contact workflow
    "atlas.apps.AtlasConfig",
    "contact.apps.ContactConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if find_spec("whitenoise"):
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
    WHITENOISE_USE_FINDERS = True

ROOT_URLCONF = "portfolio.urls"
WSGI_APPLICATION = "portfolio.wsgi.application"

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

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

# ---- portfolio-specific knobs --------------------------------------------
# Per-IP contact rate limiting (sliding window, cache-backed).
CONTACT_RATE_LIMIT = 3       # sends per window
CONTACT_RATE_WINDOW = 600    # window length in seconds

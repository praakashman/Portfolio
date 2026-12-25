"""Contact domain services — IP extraction, sliding-window rate limiting and
message persistence. Views stay thin; policy lives here so it is testable
without HTTP and swappable (e.g. Redis cache in production).
"""
import time

from django.conf import settings
from django.core.cache import cache

from .models import ContactMessage


def client_ip(request):
    """First hop of X-Forwarded-For when proxied, else REMOTE_ADDR."""
    fwd = request.META.get("HTTP_X_FORWARDED_FOR")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR") or None


def _rate_key(ip):
    return f"contact:{ip or 'unknown'}"


def rate_stamps(ip):
    """Timestamps inside the active window, oldest expired ones dropped."""
    now = time.time()
    return [t for t in cache.get(_rate_key(ip), []) if now - t < settings.CONTACT_RATE_WINDOW]


def is_rate_limited(ip):
    return len(rate_stamps(ip)) >= settings.CONTACT_RATE_LIMIT


def stamp(ip):
    stamps = rate_stamps(ip)
    stamps.append(time.time())
    cache.set(_rate_key(ip), stamps, settings.CONTACT_RATE_WINDOW)


def record_contact(cleaned, ip, user_agent=""):
    """Persist an accepted message and return it."""
    return ContactMessage.objects.create(
        name=cleaned["name"], email=cleaned["email"], topic=cleaned["topic"],
        message=cleaned["message"], ip_address=ip,
        user_agent=(user_agent or "")[:200],
    )

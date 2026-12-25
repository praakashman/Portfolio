import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portfolio.settings")

application = get_wsgi_application()


def _bootstrap_vercel_sqlite():
    """On Vercel, /var/task is read-only and db.sqlite3 is gitignored, so
    migrate and seed the ephemeral /tmp SQLite database on cold start."""
    if not os.environ.get("VERCEL"):
        return
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection

    db = settings.DATABASES.get("default", {})
    if db.get("ENGINE") != "django.db.backends.sqlite3":
        return
    if not str(db.get("NAME", "")).startswith("/tmp/"):
        return
    if "atlas_sitemeta" not in connection.introspection.table_names():
        call_command("migrate", interactive=False, verbosity=0)
        call_command("seed_data", verbosity=0)


_bootstrap_vercel_sqlite()

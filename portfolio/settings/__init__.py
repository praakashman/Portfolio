"""Settings package — the active module is chosen by DJANGO_ENV.

    DJANGO_ENV=dev  (default)  -> portfolio.settings.dev
    DJANGO_ENV=prod            -> portfolio.settings.prod

`base.py` holds everything shared; dev/prod only override what genuinely
differs (debug, security, storage). `manage.py` and `wsgi.py` both point at
this package, so no code change is needed to switch environments.
"""
import os

from .base import *  # noqa: F401,F403

_env = os.environ.get("DJANGO_ENV", "dev").strip().lower()
if _env == "prod":
    from .prod import *  # noqa: F401,F403
else:
    from .dev import *  # noqa: F401,F403

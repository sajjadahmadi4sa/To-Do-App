
import os
from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

# Set SQLite BEFORE Django initializes its database connections
settings.DATABASES["default"] = {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": "/app/db.sqlite3",
}

import django
django.setup()

from django.core.management import call_command

with open("/app/sqlite_data.json", "w", encoding="utf-8") as file:
    call_command(
        "dumpdata",
        "accounts",
        "tasks",
        "authtoken",
        "django_celery_beat",
        "admin",
        "--natural-foreign",
        "--natural-primary",
        "--indent",
        "2",
        stdout=file,
    )

print("SQLite export completed.")

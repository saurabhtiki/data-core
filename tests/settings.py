"""Minimal Django settings for data-core's own tests."""

SECRET_KEY = "tests-only"
INSTALLED_APPS = ["data_core"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
USE_TZ = True
DATA_CORE = {"MAX_FILE_MB": 20, "MAX_ROWS": 500_000, "SESSION_MEMORY_MB": 150}

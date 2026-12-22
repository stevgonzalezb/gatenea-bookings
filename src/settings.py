"""Django settings for the web app.

Part of the container layer — reads directly from os.environ for
Django-required values (SECRET_KEY, DEBUG, ALLOWED_HOSTS, DB).
All other modules read from their own _config via configure_*().
"""

import os
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

SECRET_KEY = os.environ.get(
    "NAMECHEAP_SECRET_KEY",
    "django-insecure-development-only-replace-via-env-in-production",
)

DEBUG = os.environ.get("NAMECHEAP_DEBUG", "True").lower() in ("1", "true", "yes")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "NAMECHEAP_ALLOWED_HOSTS", "localhost,127.0.0.1"
    ).split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
    "middleware.trace_id_middleware.TraceIdMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            REPO_ROOT / "src" / "templates",
            REPO_ROOT / "src" / "pages",
        ],
        "APP_DIRS": False,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "main.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.dummy",
    }
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = REPO_ROOT / "staticfiles"

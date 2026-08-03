from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parents[2]
APPS_DIR = BASE_DIR / "apps"

env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("DJANGO_SECRET_KEY", default="unsafe-dev-key")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.gis",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "django_filters",
    "apps.common",
    "apps.users",
    "apps.mosques",
    "apps.checkins",
    "apps.groups",
    "apps.invitations",
    "apps.prayer_times",
    "apps.notifications",
    "apps.analytics",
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

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
        ]},
    }
]

# GeoDjango finds libgeos/libgdal on its own where the loader search path is
# standard (the Ubuntu server). Homebrew installs them outside it, so a local
# macOS checkout points at them explicitly through the environment.
GDAL_LIBRARY_PATH = env("GDAL_LIBRARY_PATH", default=None)
GEOS_LIBRARY_PATH = env("GEOS_LIBRARY_PATH", default=None)

DATABASES = {"default": env.db("DATABASE_URL", default="sqlite:///db.sqlite3")}
if DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3":
    SPATIAL_DB_ENGINE = "django.db.backends.sqlite3"
else:
    SPATIAL_DB_ENGINE = "django.contrib.gis.db.backends.postgis"
    DATABASES["default"]["ENGINE"] = SPATIAL_DB_ENGINE

LANGUAGE_CODE = "tr-tr"
TIME_ZONE = env("DEFAULT_TIMEZONE", default="Europe/Istanbul")
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "users.User"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "apps.common.pagination.DefaultCursorPagination",
    "EXCEPTION_HANDLER": "apps.common.exceptions.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.ScopedRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/hour",
        "user": "600/hour",
        "auth": "10/minute",
        "invite_code": "20/hour",
        # Qibla, prayer times and the mosque directory are served without a
        # token, so they cannot live under the tight anonymous default.
        "public": env("PUBLIC_THROTTLE_RATE", default="120/minute"),
    },
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=env.int("ACCESS_TOKEN_LIFETIME_MINUTES", default=30)),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=env.int("REFRESH_TOKEN_LIFETIME_DAYS", default=7)),
    "BLACKLIST_AFTER_ROTATION": True,
    "ROTATE_REFRESH_TOKENS": True,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Namazda API",
    "DESCRIPTION": "Privacy-first mosque check-in backend",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Prayer time convention. Defaults follow Diyanet: 18° fajr, 17° isha and an
# asr shadow factor of 1.
PRAYER_TIMES_FAJR_ANGLE = env.float("PRAYER_TIMES_FAJR_ANGLE", default=18.0)
PRAYER_TIMES_ISHA_ANGLE = env.float("PRAYER_TIMES_ISHA_ANGLE", default=17.0)
PRAYER_TIMES_ASR_SHADOW_FACTOR = env.float("PRAYER_TIMES_ASR_SHADOW_FACTOR", default=1.0)

CHECKIN_MAX_DISTANCE_METERS = env.int("CHECKIN_MAX_DISTANCE_METERS", default=200)
CHECKIN_DUPLICATE_WINDOW_MINUTES = env.int("CHECKIN_DUPLICATE_WINDOW_MINUTES", default=120)
GROUP_DEFAULT_MEMBER_LIMIT = env.int("GROUP_DEFAULT_MEMBER_LIMIT", default=50)
INVITE_CODE_EXPIRY_DAYS = env.int("INVITE_CODE_EXPIRY_DAYS", default=7)

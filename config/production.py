from .settings import *
from decouple import config as env, Csv
import dj_database_url


# Production configuration

DEBUG = False

SECRET_KEY = env('SECRET_KEY')

ALLOWED_HOSTS = env(
    'ALLOWED_HOSTS',
    default='localhost,127.0.0.1',
    cast=Csv()
)

CSRF_TRUSTED_ORIGINS = env(
    'CSRF_TRUSTED_ORIGINS',
    default='',
    cast=Csv()
)


# PostgreSQL database

DATABASES = {
    'default': dj_database_url.parse(
        env('DATABASE_URL'),
        conn_max_age=600,
        conn_health_checks=True
    )
}


# WhiteNoise middleware

MIDDLEWARE = list(MIDDLEWARE)

whitenoise_middleware = (
    'whitenoise.middleware.WhiteNoiseMiddleware'
)

if whitenoise_middleware not in MIDDLEWARE:
    MIDDLEWARE.insert(1, whitenoise_middleware)


# Static files

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STORAGES = {
    'default': {
        'BACKEND': (
            'django.core.files.storage.FileSystemStorage'
        ),
    },
    'staticfiles': {
        'BACKEND': (
            'whitenoise.storage.'
            'CompressedManifestStaticFilesStorage'
        ),
    },
}


# Redis channel layer

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': (
            'channels_redis.core.RedisChannelLayer'
        ),
        'CONFIG': {
            'hosts': [
                {
                    'address': env('REDIS_URL'),
                    'socket_timeout': None,
                    'socket_connect_timeout': 10,
                }
            ],
        },
    },
}


# Redis cache

CACHES = {
    'default': {
        'BACKEND': (
            'django.core.cache.backends.redis.RedisCache'
        ),
        'LOCATION': env('REDIS_URL'),
    },
}


# Production security

SECURE_SSL_REDIRECT = env(
    'SECURE_SSL_REDIRECT',
    default=True,
    cast=bool
)

SESSION_COOKIE_SECURE = True

CSRF_COOKIE_SECURE = True

SESSION_COOKIE_HTTPONLY = True

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = 'DENY'

SECURE_HSTS_SECONDS = env(
    'SECURE_HSTS_SECONDS',
    default=0,
    cast=int
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = False

SECURE_HSTS_PRELOAD = False


# Logging

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}
# Support JWT API clients and authenticated browser sessions.
REST_FRAMEWORK = {
    **globals().get("REST_FRAMEWORK", {}),
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
}

# Email delivery is not required by the assignment.
MAILERS = {'default': {'BACKEND': 'django.core.mail.backends.smtp.EmailBackend'}}

from .base import *

DEBUG         = True
ALLOWED_HOSTS = ['*']

# SQLite pour le développement
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME':    BASE_DIR / 'db.sqlite3',
    }
}

# Emails dans la console en dev
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Django Debug Toolbar (optionnel)
INTERNAL_IPS = ['127.0.0.1']

# CORS permissif en dev
CORS_ALLOW_ALL_ORIGINS = True

# Désactiver HTTPS en dev
SECURE_SSL_REDIRECT = False
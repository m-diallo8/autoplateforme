"""
Configuration Django pour AutoPlateforme
Fichier : config/settings.py
"""

from pathlib import Path
from decouple import config
import os

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION DE BASE
# ═══════════════════════════════════════════════════════════════════════════

# Chemin racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ═══════════════════════════════════════════════════════════════════════════
# SÉCURITÉ - CLÉS ET MODE
# ═══════════════════════════════════════════════════════════════════════════

# Clé secrète - Ne jamais commiter la valeur par défaut en production
SECRET_KEY = config('SECRET_KEY', default='changez-moi-en-production-123456789')

# Mode debug - Toujours False en production
DEBUG = config('DEBUG', default=False, cast=bool)

# Hôtes autorisés
ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='127.0.0.1,localhost'
).split(',')

# ═══════════════════════════════════════════════════════════════════════════
# APPLICATIONS INSTALLÉES
# ═══════════════════════════════════════════════════════════════════════════

INSTALLED_APPS = [
    # Django core
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Librairies tierces
    'rest_framework',
    
    # Applications du projet AutoPlateforme
    'accounts',
    'vehicles',
    'orders',
    'rentals',
    'payments',
]

# ═══════════════════════════════════════════════════════════════════════════
# MIDDLEWARES (Avec middleware personnalisés)
# ═══════════════════════════════════════════════════════════════════════════

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'config.middleware.SecurityHeadersMiddleware',      # ← En-têtes de sécurité
    'config.middleware.RateLimitMiddleware',           # ← Limitation de débit
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION DES URLS ET TEMPLATES
# ═══════════════════════════════════════════════════════════════════════════

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ═══════════════════════════════════════════════════════════════════════════
# BASE DE DONNÉES - SQLite pour développement
# ═══════════════════════════════════════════════════════════════════════════

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ═══════════════════════════════════════════════════════════════════════════
# MODÈLE UTILISATEUR PERSONNALISÉ
# ═══════════════════════════════════════════════════════════════════════════

AUTH_USER_MODEL = 'accounts.CustomUser'

# ═══════════════════════════════════════════════════════════════════════════
# FICHIERS STATIQUES ET MÉDIAS
# ═══════════════════════════════════════════════════════════════════════════

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ═══════════════════════════════════════════════════════════════════════════
# INTERNATIONALISATION
# ═══════════════════════════════════════════════════════════════════════════

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Bamako'  # Fuseau horaire du Mali/Sénégal
USE_I18N = True
USE_TZ = True

# ═══════════════════════════════════════════════════════════════════════════
# TYPE DE CHAMP PAR DÉFAUT
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ═══════════════════════════════════════════════════════════════════════════
# SÉCURITÉ - CSRF
# ═══════════════════════════════════════════════════════════════════════════

CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_TRUSTED_ORIGINS = config(
    'CSRF_TRUSTED_ORIGINS',
    default='http://localhost:8000,http://127.0.0.1:8000'
).split(',')

# ═══════════════════════════════════════════════════════════════════════════
# SÉCURITÉ - SESSIONS
# ═══════════════════════════════════════════════════════════════════════════

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7   # 7 jours
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ═══════════════════════════════════════════════════════════════════════════
# REDIRECTIONS AUTHENTIFICATION
# ═══════════════════════════════════════════════════════════════════════════

LOGIN_URL = '/comptes/connexion/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/comptes/connexion/'

# ═══════════════════════════════════════════════════════════════════════════
# VALIDATEURS DE MOTS DE PASSE
# ═══════════════════════════════════════════════════════════════════════════

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8},
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# ═══════════════════════════════════════════════════════════════════════════
# UPLOAD DE FICHIERS - Limites de taille
# ═══════════════════════════════════════════════════════════════════════════

# Taille maximale : 5 Mo
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024      # 5 MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024      # 5 MB

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION HTTPS (ACTIVE UNIQUEMENT EN PRODUCTION)
# ═══════════════════════════════════════════════════════════════════════════

if not DEBUG:
    # Redirection HTTPS
    SECURE_SSL_REDIRECT = True
    
    # HSTS (HTTP Strict Transport Security)
    SECURE_HSTS_SECONDS = 31536000   # 1 an
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    
    # En-têtes de sécurité
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    
    # Cookies sécurisés
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    
    # X-Frame-Options pour empêcher le clickjacking
    X_FRAME_OPTIONS = 'DENY'

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING - Gestion des logs
# ═══════════════════════════════════════════════════════════════════════════

# Création du dossier logs s'il n'existe pas
LOGS_DIR = BASE_DIR / 'logs'
if not LOGS_DIR.exists():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'WARNING',
            'class': 'logging.FileHandler',
            'filename': LOGS_DIR / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO' if DEBUG else 'WARNING',
    },
    'loggers': {
        'django.security': {
            'handlers': ['file'],
            'level': 'WARNING',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['file'],
            'level': 'WARNING',
            'propagate': False,
        },
        'config.middleware': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# ═══════════════════════════════════════════════════════════════════════════
# DRF - DJANGO REST FRAMEWORK
# ═══════════════════════════════════════════════════════════════════════════

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day',
    },
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
}

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION EMAIL (à configurer en production)
# ═══════════════════════════════════════════════════════════════════════════

# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
# EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
# EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
# EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
# EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')

import os
from django.core.wsgi import get_wsgi_application

# Utilise prod par défaut, dev si variable non définie
os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings.prod'
)

application = get_wsgi_application()
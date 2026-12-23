"""Le point d'entrée utilisé par le vrai serveur (Gunicorn)."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cantine.settings")
application = get_wsgi_application()

"""
ASGI config for plantillas_proyecto project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/

En español: es la puerta de entrada de Django cuando se publica en un servidor
ASGI (uvicorn, daphne...). Con "python manage.py runserver" no se usa directamente.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "plantillas_proyecto.settings")

application = get_asgi_application()

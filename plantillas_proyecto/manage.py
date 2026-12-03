#!/usr/bin/env python
"""Django's command-line utility for administrative tasks.

Punto de entrada de los comandos de Django. Ejemplos:
    python manage.py runserver        inicia la API en http://localhost:8000
    python manage.py migrate          aplica las migraciones a la base de datos
    python manage.py test             corre las pruebas
    python manage.py createsuperuser  crea un administrador
"""

import os
import sys


def main():
    """Run administrative tasks."""
    # Le dice a Django dónde está la configuración (plantillas_proyecto/settings.py)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "plantillas_proyecto.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

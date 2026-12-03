"""Configuración de la app portal. Django la carga porque está en INSTALLED_APPS (settings.py)."""
from django.apps import AppConfig


class PortalConfig(AppConfig):
    """App del portal: servicios, ubicaciones, reportes, sugerencias y conducta."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portal'
    verbose_name = 'CECYTOS WEB REPORTES E INCIDENCIAS'

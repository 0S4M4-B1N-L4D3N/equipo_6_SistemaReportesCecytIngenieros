"""Configuración de la app cuentas1. Django la carga porque está en INSTALLED_APPS (settings.py)."""
from django.apps import AppConfig


class CuentasConfig(AppConfig):
    """App de cuentas: perfiles, roles, registro e inicio de sesión."""
    default_auto_field = 'django.db.models.BigAutoField'   # tipo de la columna id de los modelos nuevos
    name = 'cuentas1'                                       # nombre de la carpeta de la app

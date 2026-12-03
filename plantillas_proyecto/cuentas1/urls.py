"""Rutas de cuentas. Todas empiezan con /api/auth/ (ver plantillas_proyecto/urls.py)."""
from django.urls import path

from . import api

urlpatterns = [
    path('registro/', api.registro, name='registro'),
    path('login/', api.login, name='login'),
    path('logout/', api.logout, name='logout'),
    path('perfil/', api.perfil, name='perfil'),
]

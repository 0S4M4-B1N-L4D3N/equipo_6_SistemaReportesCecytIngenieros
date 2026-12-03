"""Rutas de cuentas. Todas empiezan con /api/auth/ (ver plantillas_proyecto/urls.py).

Cómo se arma una dirección completa:
    plantillas_proyecto/urls.py tiene   path('api/auth/', include('cuentas1.urls'))
    este archivo tiene                  path('login/', ...)
    resultado:                          /api/auth/login/
"""
from django.urls import path

from . import api        # las funciones-vista de cuentas1/api.py

# path(dirección, vista que la atiende, name=nombre interno para usar con reverse())
urlpatterns = [
    path('registro/', api.registro, name='registro'),   # POST  crear cuenta
    path('login/', api.login, name='login'),            # POST  iniciar sesión -> token
    path('logout/', api.logout, name='logout'),         # POST  cerrar sesión (borra el token)
    path('perfil/', api.perfil, name='perfil'),         # GET / PATCH  datos del usuario actual
]

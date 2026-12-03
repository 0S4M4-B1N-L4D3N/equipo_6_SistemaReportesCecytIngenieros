"""Direcciones principales del proyecto (ROOT_URLCONF en settings.py).

Cuando llega una petición, Django recorre urlpatterns de arriba hacia abajo y usa la
primera que coincide. include() manda el resto de la dirección al urls.py de una app:
    /api/auth/login/  -> 'api/auth/' coincide -> cuentas1/urls.py recibe 'login/'
    /api/servicios/   -> 'api/' coincide      -> portal/urls.py recibe 'servicios/'
El orden importa: 'api/auth/' va antes que 'api/' para que no lo atrape portal.
"""
from django.contrib import admin
from django.urls import include, path

# Nombre que se ve en el admin de Django (/admin/)
admin.site.site_header = 'CECYTOS WEB REPORTES E INCIDENCIAS'   # encabezado de cada página
admin.site.site_title = 'CECYTOS WEB'                            # título de la pestaña
admin.site.index_title = 'Administración'                        # título de la página principal

# Django funciona solo como API (el sitio lo hace React, en la carpeta frontend/)
urlpatterns = [
    path('admin/', admin.site.urls),                # panel de Django (http://localhost:8000/admin/)
    path('api/auth/', include('cuentas1.urls')),   # registro, login, logout, perfil
    path('api/', include('portal.urls')),          # servicios, ubicaciones, incidencias, sugerencias...
]

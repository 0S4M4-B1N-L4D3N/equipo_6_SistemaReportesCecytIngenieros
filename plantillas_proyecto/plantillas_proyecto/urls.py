from django.contrib import admin
from django.urls import include, path

# Nombre que se ve en el admin de Django (/admin/)
admin.site.site_header = 'CECYTOS WEB REPORTES E INCIDENCIAS'
admin.site.site_title = 'CECYTOS WEB'
admin.site.index_title = 'Administración'

# Django funciona solo como API (el sitio lo hace React, en la carpeta frontend/)
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('cuentas1.urls')),   # registro, login, logout, perfil
    path('api/', include('portal.urls')),          # servicios, ubicaciones, incidencias, sugerencias...
]

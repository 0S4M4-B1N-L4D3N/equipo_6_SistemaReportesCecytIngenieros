"""Rutas del portal. Todas empiezan con /api/ (ver plantillas_proyecto/urls.py)."""
from django.urls import path
from rest_framework.routers import DefaultRouter

from . import api

# El router crea solas las rutas de lista y detalle de cada ViewSet:
#   /api/servicios/  y  /api/servicios/<id>/
router = DefaultRouter()
router.register('servicios', api.ServicioViewSet, basename='servicio')
router.register('ubicaciones', api.UbicacionViewSet, basename='ubicacion')
router.register('incidencias', api.IncidenciaViewSet, basename='incidencia')
router.register('sugerencias', api.SugerenciaViewSet, basename='sugerencia')
router.register('usuarios', api.UsuarioViewSet, basename='usuario')
router.register('conducta', api.ReporteConductaViewSet, basename='conducta')

urlpatterns = [
    path('resumen/', api.resumen, name='resumen'),
    path('estadisticas/', api.estadisticas, name='estadisticas'),
    path('alumnos/', api.alumnos, name='alumnos'),
] + router.urls

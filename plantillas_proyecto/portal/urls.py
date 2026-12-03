"""Rutas del portal. Todas empiezan con /api/ (ver plantillas_proyecto/urls.py).

CÓMO FUNCIONA EL ROUTER
-----------------------
router.register('servicios', ServicioViewSet) crea solo estas direcciones:
    /api/servicios/        GET (lista), POST (crear)
    /api/servicios/<id>/   GET (uno), PUT/PATCH (editar), DELETE (borrar)
y una por cada @action del ViewSet, por ejemplo /api/incidencias/<id>/estado/.
Las acciones que el ViewSet no tenga responden 405 (método no permitido).

basename es el nombre interno de las rutas ('servicio-list', 'servicio-detail'...).
"""
from django.urls import path
from rest_framework.routers import DefaultRouter

from . import api

# El router crea solas las rutas de lista y detalle de cada ViewSet:
#   /api/servicios/  y  /api/servicios/<id>/
router = DefaultRouter()
router.register('servicios', api.ServicioViewSet, basename='servicio')
router.register('ubicaciones', api.UbicacionViewSet, basename='ubicacion')
router.register('incidencias', api.IncidenciaViewSet, basename='incidencia')    # + <id>/estado/
router.register('sugerencias', api.SugerenciaViewSet, basename='sugerencia')
router.register('usuarios', api.UsuarioViewSet, basename='usuario')             # + <id>/rol/
router.register('conducta', api.ReporteConductaViewSet, basename='conducta')

# Vistas sueltas (funciones) que no son ViewSets se agregan a mano con path().
# Al final se suman las rutas que generó el router.
urlpatterns = [
    path('resumen/', api.resumen, name='resumen'),              # contadores del panel
    path('estadisticas/', api.estadisticas, name='estadisticas'),  # totales para el admin
    path('alumnos/', api.alumnos, name='alumnos'),              # lista para reportes de conducta
] + router.urls

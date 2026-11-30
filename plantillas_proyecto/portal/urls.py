from django.urls import path

from . import views, views_admin as adm

urlpatterns = [
    # ---------- Alumno ----------
    path('', views.inicio, name='home'),
    path('panel/', views.panel, name='panel'),
    path('reportes/', views.reportes, name='reportes'),
    path('sugerencias/', views.sugerencias, name='sugerencias'),
    path('perfil/', views.perfil, name='perfil'),
    path('servicios/', views.servicios, name='servicios'),
    path('ubicaciones/', views.ubicaciones, name='ubicaciones'),

    # ---------- Administración ----------
    path('administracion/', adm.estadisticas, name='adm_estadisticas'),

    path('administracion/usuarios/', adm.usuarios, name='adm_usuarios'),
    path('administracion/usuarios/<int:pk>/eliminar/', adm.usuario_eliminar, name='adm_usuario_eliminar'),

    path('administracion/servicios/', adm.servicios, name='adm_servicios'),
    path('administracion/servicios/nuevo/', adm.servicio_nuevo, name='adm_servicio_nuevo'),
    path('administracion/servicios/<int:pk>/editar/', adm.servicio_editar, name='adm_servicio_editar'),
    path('administracion/servicios/<int:pk>/eliminar/', adm.servicio_eliminar, name='adm_servicio_eliminar'),

    path('administracion/problemas/', adm.problemas, name='adm_problemas'),
    path('administracion/problemas/<int:pk>/editar/', adm.problema_editar, name='adm_problema_editar'),
    path('administracion/problemas/<int:pk>/eliminar/', adm.problema_eliminar, name='adm_problema_eliminar'),

    path('administracion/ubicaciones/', adm.ubicaciones, name='adm_ubicaciones'),
    path('administracion/ubicaciones/nueva/', adm.ubicacion_nueva, name='adm_ubicacion_nueva'),
    path('administracion/ubicaciones/<int:pk>/editar/', adm.ubicacion_editar, name='adm_ubicacion_editar'),
    path('administracion/ubicaciones/<int:pk>/eliminar/', adm.ubicacion_eliminar, name='adm_ubicacion_eliminar'),

    path('administracion/sugerencias/', adm.sugerencias, name='adm_sugerencias'),
    path('administracion/sugerencias/<int:pk>/eliminar/', adm.sugerencia_eliminar, name='adm_sugerencia_eliminar'),
]

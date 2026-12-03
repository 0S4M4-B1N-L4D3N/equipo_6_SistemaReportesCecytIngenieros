"""Modelos del portal que se pueden ver y editar en /admin/ de Django.

admin.site.register(Modelo) agrega el modelo al panel con una página de lista y un
formulario de edición generados automáticamente a partir de sus campos.
Para personalizarlo se crea una clase ModelAdmin (como ReporteConductaAdmin).
"""
from django.contrib import admin
from .models import Incidencia, ReporteConducta, Servicio, Sugerencia, Ubicacion

# Registro simple: lista y formulario por defecto
admin.site.register(Servicio)
admin.site.register(Ubicacion)
admin.site.register(Incidencia)
admin.site.register(Sugerencia)


@admin.register(ReporteConducta)
class ReporteConductaAdmin(admin.ModelAdmin):
    """Lista de reportes de conducta en /admin/ con filtro por gravedad."""
    list_display = ('asunto', 'alumno', 'docente', 'gravedad', 'fecha')   # columnas de la lista
    list_filter = ('gravedad',)                                           # filtro en la barra lateral

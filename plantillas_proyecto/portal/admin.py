"""Modelos del portal que se pueden ver y editar en /admin/ de Django."""
from django.contrib import admin
from .models import Incidencia, ReporteConducta, Servicio, Sugerencia, Ubicacion

admin.site.register(Servicio)
admin.site.register(Ubicacion)
admin.site.register(Incidencia)
admin.site.register(Sugerencia)


@admin.register(ReporteConducta)
class ReporteConductaAdmin(admin.ModelAdmin):
    """Lista de reportes de conducta en /admin/ con filtro por gravedad."""
    list_display = ('asunto', 'alumno', 'docente', 'gravedad', 'fecha')
    list_filter = ('gravedad',)

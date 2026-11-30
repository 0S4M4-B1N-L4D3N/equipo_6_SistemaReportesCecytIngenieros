from django.contrib import admin
from .models import Servicio, Ubicacion, Incidencia, Sugerencia

admin.site.register(Servicio)
admin.site.register(Ubicacion)
admin.site.register(Incidencia)
admin.site.register(Sugerencia)

"""Modelos del portal (las tablas de la base de datos).

  Servicio         servicios que se pueden reportar
  Ubicacion        lugares del plantel
  Incidencia       reportes de problemas (usuario + servicio + ubicación + estado)
  Sugerencia       propuestas de mejora
  ReporteConducta  reportes de comportamiento (docente -> alumno)

Los usuarios son el User de Django; su rol está en cuentas1.models.Perfil.
"""
from django.conf import settings
from django.db import models


class Servicio(models.Model):
    """Servicio de la escuela que se puede reportar (baños, cafetería, internet...).
    Si activo=False ya no aparece para alumnos ni se puede elegir en un reporte nuevo."""
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField('descripción', blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Ubicacion(models.Model):
    """Lugar del plantel donde ocurre un problema (edificio, laboratorio, patio...)."""
    nombre = models.CharField(max_length=100)
    direccion = models.CharField('dirección', max_length=150)
    descripcion = models.TextField('descripción', blank=True)

    class Meta:
        verbose_name_plural = 'ubicaciones'

    def __str__(self):
        return self.nombre


class Incidencia(models.Model):
    """Reporte de un problema en un servicio (en el sitio se llama \"Reporte\" o \"Problema\").
    Lo crea cualquier usuario (menos el tutor); solo el administrador cambia su estado."""
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('resuelto', 'Resuelto'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='incidencias')
    titulo = models.CharField('problema', max_length=150)
    # SET_NULL: si se borra el servicio o la ubicación, el reporte se conserva sin ese dato
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True)
    descripcion = models.TextField('descripción del problema')
    ubicacion = models.ForeignKey(Ubicacion, on_delete=models.SET_NULL, null=True, verbose_name='ubicación')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']   # los más recientes primero

    def __str__(self):
        return self.titulo


class Sugerencia(models.Model):
    """Propuesta de mejora que escribe un usuario. Solo la ve su autor, el tutor y el administrador."""
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sugerencias')
    titulo = models.CharField('título de la propuesta', max_length=150)
    propuesta = models.TextField('propuesta / desarrollo')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return self.titulo


class ReporteConducta(models.Model):
    """Reporte que un docente hace sobre el comportamiento de un alumno.
    docente = quien lo hizo (se pone solo, no se puede falsificar); alumno = a quién se reporta."""
    GRAVEDADES = [
        ('leve', 'Leve'),
        ('moderada', 'Moderada'),
        ('grave', 'Grave'),
    ]
    docente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reportes_hechos')
    alumno = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reportes_recibidos')
    asunto = models.CharField(max_length=150)
    descripcion = models.TextField('descripción')
    gravedad = models.CharField(max_length=10, choices=GRAVEDADES, default='leve')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'reporte de conducta'
        verbose_name_plural = 'reportes de conducta'

    def __str__(self):
        return f'{self.asunto} ({self.alumno})'

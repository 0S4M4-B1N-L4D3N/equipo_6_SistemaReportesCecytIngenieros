from django.conf import settings
from django.db import models


class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField('descripción', blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Ubicacion(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.CharField('dirección', max_length=150)
    descripcion = models.TextField('descripción', blank=True)

    class Meta:
        verbose_name_plural = 'ubicaciones'

    def __str__(self):
        return self.nombre


class Incidencia(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('resuelto', 'Resuelto'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='incidencias')
    titulo = models.CharField('problema', max_length=150)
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
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sugerencias')
    titulo = models.CharField('título de la propuesta', max_length=150)
    propuesta = models.TextField('propuesta / desarrollo')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return self.titulo

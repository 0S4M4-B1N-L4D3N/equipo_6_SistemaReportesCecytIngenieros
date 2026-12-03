"""Modelos del portal (las tablas de la base de datos).

  Servicio         servicios que se pueden reportar
  Ubicacion        lugares del plantel
  Incidencia       reportes de problemas (usuario + servicio + ubicación + estado)
  Sugerencia       propuestas de mejora
  ReporteConducta  reportes de comportamiento (docente -> alumno)

Los usuarios son el User de Django; su rol está en cuentas1.models.Perfil.

CÓMO FUNCIONA
-------------
Cada clase es una tabla y cada atributo models.XxxField es una columna.
Django agrega solo la columna "id" (llave primaria).
Si se cambia algo aquí hay que correr:
    python manage.py makemigrations   (genera el archivo de cambios en migrations/)
    python manage.py migrate          (aplica el cambio a db.sqlite3)

Tipos de campo usados:
  CharField      texto corto (necesita max_length)
  TextField      texto largo sin límite
  BooleanField   sí / no
  DateTimeField  fecha y hora (auto_now_add=True: se pone sola al crear)
  ForeignKey     relación "muchos a uno" con otra tabla (guarda el id del otro registro)

El primer texto de un campo ('descripción', 'problema'...) es su nombre "bonito"
(verbose_name), el que se ve en /admin/ y en los mensajes de error.
"""
from django.conf import settings       # settings.AUTH_USER_MODEL apunta al modelo User de Django
from django.db import models


class Servicio(models.Model):
    """Servicio de la escuela que se puede reportar (baños, cafetería, internet...).
    Si activo=False ya no aparece para alumnos ni se puede elegir en un reporte nuevo."""
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField('descripción', blank=True)    # blank=True: puede quedar vacío
    activo = models.BooleanField(default=True)

    def __str__(self):
        # Texto que representa al objeto (en /admin/, en listas desplegables y en la consola)
        return self.nombre


class Ubicacion(models.Model):
    """Lugar del plantel donde ocurre un problema (edificio, laboratorio, patio...)."""
    nombre = models.CharField(max_length=100)
    direccion = models.CharField('dirección', max_length=150)
    descripcion = models.TextField('descripción', blank=True)

    class Meta:
        verbose_name_plural = 'ubicaciones'     # si no, /admin/ diría "Ubicacions"

    def __str__(self):
        return self.nombre


class Incidencia(models.Model):
    """Reporte de un problema en un servicio (en el sitio se llama \"Reporte\" o \"Problema\").
    Lo crea cualquier usuario (menos el tutor); solo el administrador cambia su estado."""
    # choices: (valor guardado, texto que se muestra). get_estado_display() devuelve el texto.
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('resuelto', 'Resuelto'),
    ]
    # Quién lo reportó. CASCADE: si se borra la cuenta, se borran sus reportes.
    # related_name='incidencias' permite hacer usuario.incidencias.all() / .count()
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='incidencias')
    titulo = models.CharField('problema', max_length=150)
    # SET_NULL: si se borra el servicio o la ubicación, el reporte se conserva sin ese dato
    # (null=True es necesario para poder dejarlo vacío)
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True)
    descripcion = models.TextField('descripción del problema')
    ubicacion = models.ForeignKey(Ubicacion, on_delete=models.SET_NULL, null=True, verbose_name='ubicación')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']   # los más recientes primero (el "-" significa descendente)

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
    # Hay DOS relaciones con User, por eso cada una necesita su propio related_name:
    #   docente.reportes_hechos.all()    -> reportes que hizo un docente
    #   alumno.reportes_recibidos.all()  -> reportes que recibió un alumno
    docente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reportes_hechos')
    alumno = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reportes_recibidos')
    asunto = models.CharField(max_length=150)
    descripcion = models.TextField('descripción')
    gravedad = models.CharField(max_length=10, choices=GRAVEDADES, default='leve')
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'reporte de conducta'               # nombres que se ven en /admin/
        verbose_name_plural = 'reportes de conducta'

    def __str__(self):
        return f'{self.asunto} ({self.alumno})'

"""Modelos de la app de cuentas (cuentas1).

Django ya trae el modelo User (correo, contraseña, nombre). Aquí se agrega Perfil,
una tabla 1 a 1 con User que guarda:
  - el tipo de cuenta (rol): alumno, docente, tutor o administrador
  - los datos escolares: nombre completo, número de control, CURP y C.C.T.

También están las funciones rol_de / es_admin / es_tutor / es_docente, que usa
toda la API para decidir qué puede hacer cada usuario.
"""
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


# Formatos oficiales (se guardan en mayúsculas)
validar_curp = RegexValidator(
    r'^[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d$',
    'La CURP debe tener 18 caracteres con el formato oficial (por ejemplo GODE561231HDFRRN09).',
)
validar_cct = RegexValidator(
    r'^\d{2}[A-Z]{3}\d{4}[A-Z]$',
    'La C.C.T. debe tener 10 caracteres: 2 números, 3 letras, 4 números y 1 letra (por ejemplo 15ECT0001K).',
)
validar_numero_control = RegexValidator(
    r'^[A-Z0-9-]{4,20}$',
    'El número de control solo lleva letras, números o guiones (de 4 a 20 caracteres).',
)


class Perfil(models.Model):
    """Datos extra de cada usuario: tipo de cuenta (rol) y datos escolares."""
    ALUMNO = 'alumno'
    DOCENTE = 'docente'
    TUTOR = 'tutor'
    ADMIN = 'admin'
    ROLES = [
        (ALUMNO, 'Alumno'),
        (DOCENTE, 'Docente'),
        (TUTOR, 'Tutor'),
        (ADMIN, 'Administrador'),
    ]

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=10, choices=ROLES, default=ALUMNO)

    nombre_completo = models.CharField('nombre completo', max_length=200, blank=True)
    # unique + null: dos personas no pueden tener el mismo, pero se puede dejar vacío
    numero_control = models.CharField('número de control', max_length=20, unique=True, null=True, blank=True,
                                      validators=[validar_numero_control],
                                      error_messages={'unique': 'Ya hay una cuenta con ese número de control.'})
    curp = models.CharField('CURP', max_length=18, unique=True, null=True, blank=True, validators=[validar_curp],
                            error_messages={'unique': 'Ya hay una cuenta con esa CURP.'})
    cct = models.CharField('C.C.T.', max_length=10, blank=True, validators=[validar_cct],
                           help_text='Clave de Centro de Trabajo de la escuela')

    class Meta:
        verbose_name_plural = 'perfiles'

    def save(self, *args, **kwargs):
        # Mayúsculas, y vacío = None para que "unique" permita varios perfiles sin dato
        self.numero_control = (self.numero_control or '').strip().upper() or None
        self.curp = (self.curp or '').strip().upper() or None
        self.cct = (self.cct or '').strip().upper()
        self.nombre_completo = self.nombre_completo.strip()
        super().save(*args, **kwargs)
        # El nombre completo también se copia al usuario de Django (es el que se muestra en el sitio)
        if self.nombre_completo and self.usuario.first_name != self.nombre_completo[:150]:
            self.usuario.first_name = self.nombre_completo[:150]
            self.usuario.save(update_fields=['first_name'])

    def __str__(self):
        return f'{self.usuario} ({self.get_rol_display()})'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, **kwargs):
    """Cada usuario nuevo recibe su perfil. Un superusuario (createsuperuser) es administrador."""
    if created:
        Perfil.objects.create(usuario=instance, rol=Perfil.ADMIN if instance.is_superuser else Perfil.ALUMNO,
                              nombre_completo=instance.first_name)


def rol_de(usuario):
    """Rol del usuario. Un superusuario de Django siempre cuenta como administrador."""
    if usuario.is_superuser:
        return Perfil.ADMIN
    perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
    return perfil.rol


def es_admin(usuario):
    """True si el usuario inició sesión y es administrador (o superusuario)."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.ADMIN)


def es_tutor(usuario):
    """El tutor puede VER todo (reportes y sugerencias de todos), pero no crear, editar ni borrar."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.TUTOR)


def es_docente(usuario):
    """True si el usuario es docente (puede hacer reportes de conducta)."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.DOCENTE)

"""Modelos de la app de cuentas (cuentas1).

Django ya trae el modelo User (correo, contraseña, nombre). Aquí se agrega Perfil,
una tabla 1 a 1 con User que guarda:
  - el tipo de cuenta (rol): alumno, docente, tutor o administrador
  - los datos escolares: nombre completo, número de control, CURP y C.C.T.

También están las funciones rol_de / es_admin / es_tutor / es_docente, que usa
toda la API para decidir qué puede hacer cada usuario.

CÓMO FUNCIONA
-------------
1. Alguien crea un usuario (registro, panel de admin o createsuperuser).
2. Django guarda el User y lanza la señal post_save.
3. La función crear_perfil() escucha esa señal y crea su Perfil automáticamente.
4. Cada vez que la API necesita saber qué puede hacer un usuario, llama a
   rol_de(usuario) o a es_admin / es_tutor / es_docente.
"""
from django.conf import settings                          # settings.AUTH_USER_MODEL = el modelo User de Django
from django.core.validators import RegexValidator         # valida un texto con una expresión regular
from django.db import models
from django.db.models.signals import post_save            # señal que Django manda DESPUÉS de guardar un objeto
from django.dispatch import receiver                      # decorador para "escuchar" una señal


# ---------------------------------------------------------------------------
# Validadores de formato
# ---------------------------------------------------------------------------
# Un RegexValidator revisa que el texto coincida con la expresión regular.
# Si no coincide, Django devuelve el mensaje de error (React lo muestra bajo el campo).
# Los valores se pasan a mayúsculas antes de validar, por eso las expresiones solo usan A-Z.

# CURP: 4 letras + 6 números (fecha AAMMDD) + sexo (H, M o X) + 5 letras + 1 letra o número + 1 número
validar_curp = RegexValidator(
    r'^[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d$',
    'La CURP debe tener 18 caracteres con el formato oficial (por ejemplo GODE561231HDFRRN09).',
)
# C.C.T.: 2 números (estado) + 3 letras (tipo de escuela) + 4 números + 1 letra de verificación
validar_cct = RegexValidator(
    r'^\d{2}[A-Z]{3}\d{4}[A-Z]$',
    'La C.C.T. debe tener 10 caracteres: 2 números, 3 letras, 4 números y 1 letra (por ejemplo 15ECT0001K).',
)
# Número de control: cada escuela lo arma distinto, así que solo se pide letras, números o guiones
validar_numero_control = RegexValidator(
    r'^[A-Z0-9-]{4,20}$',
    'El número de control solo lleva letras, números o guiones (de 4 a 20 caracteres).',
)


class Perfil(models.Model):
    """Datos extra de cada usuario: tipo de cuenta (rol) y datos escolares."""

    # Valores que se guardan en la base de datos para cada rol.
    # Se usan como constantes (Perfil.ALUMNO, Perfil.ADMIN...) para no escribir el texto a mano.
    ALUMNO = 'alumno'
    DOCENTE = 'docente'
    TUTOR = 'tutor'
    ADMIN = 'admin'
    # choices: (valor guardado, texto que se muestra). get_rol_display() devuelve el texto.
    ROLES = [
        (ALUMNO, 'Alumno'),
        (DOCENTE, 'Docente'),
        (TUTOR, 'Tutor'),
        (ADMIN, 'Administrador'),
    ]

    # Relación 1 a 1 con el usuario de Django.
    #   on_delete=CASCADE   -> si se borra el usuario, se borra su perfil
    #   related_name='perfil' -> desde un usuario se llega con usuario.perfil
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    # Tipo de cuenta. Toda cuenta nueva empieza como alumno.
    rol = models.CharField(max_length=10, choices=ROLES, default=ALUMNO)

    # blank=True: el formulario de /admin/ permite dejarlo vacío (el registro sí lo exige)
    nombre_completo = models.CharField('nombre completo', max_length=200, blank=True)
    # unique + null: dos personas no pueden tener el mismo, pero se puede dejar vacío
    # (en SQL, varios NULL no cuentan como repetidos; varios '' sí, por eso se guarda None)
    numero_control = models.CharField('número de control', max_length=20, unique=True, null=True, blank=True,
                                      validators=[validar_numero_control],
                                      error_messages={'unique': 'Ya hay una cuenta con ese número de control.'})
    curp = models.CharField('CURP', max_length=18, unique=True, null=True, blank=True, validators=[validar_curp],
                            error_messages={'unique': 'Ya hay una cuenta con esa CURP.'})
    # La C.C.T. es de la escuela, así que varias personas pueden tener la misma (no es unique)
    cct = models.CharField('C.C.T.', max_length=10, blank=True, validators=[validar_cct],
                           help_text='Clave de Centro de Trabajo de la escuela')

    class Meta:
        verbose_name_plural = 'perfiles'      # nombre en plural que se ve en /admin/

    def save(self, *args, **kwargs):
        # save() se ejecuta cada vez que se guarda un perfil, venga de donde venga
        # (API, /admin/ o código). Por eso aquí se limpian los datos.

        # Mayúsculas, y vacío = None para que "unique" permita varios perfiles sin dato
        # (x or '') evita error si el valor es None; (... or None) convierte '' en None
        self.numero_control = (self.numero_control or '').strip().upper() or None
        self.curp = (self.curp or '').strip().upper() or None
        self.cct = (self.cct or '').strip().upper()
        self.nombre_completo = self.nombre_completo.strip()
        super().save(*args, **kwargs)        # guarda de verdad en la base de datos
        # El nombre completo también se copia al usuario de Django (es el que se muestra en el sitio)
        # User.first_name solo acepta 150 caracteres, por eso el [:150]
        if self.nombre_completo and self.usuario.first_name != self.nombre_completo[:150]:
            self.usuario.first_name = self.nombre_completo[:150]
            # update_fields: solo actualiza esa columna (más rápido y no toca la contraseña)
            self.usuario.save(update_fields=['first_name'])

    def __str__(self):
        # Texto que se ve en /admin/ y en la consola, por ejemplo: "ana@x.com (Alumno)"
        return f'{self.usuario} ({self.get_rol_display()})'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, **kwargs):
    """Cada usuario nuevo recibe su perfil. Un superusuario (createsuperuser) es administrador."""
    # Django llama a esta función cada vez que se guarda un User.
    #   instance = el usuario que se guardó
    #   created  = True solo la primera vez (cuando se crea), False cuando se actualiza
    if created:
        Perfil.objects.create(usuario=instance, rol=Perfil.ADMIN if instance.is_superuser else Perfil.ALUMNO,
                              nombre_completo=instance.first_name)


# ---------------------------------------------------------------------------
# Funciones para saber el rol. Las usan las vistas y los permisos de la API.
# ---------------------------------------------------------------------------

def rol_de(usuario):
    """Rol del usuario. Un superusuario de Django siempre cuenta como administrador."""
    if usuario.is_superuser:
        return Perfil.ADMIN
    # get_or_create: si por algún motivo el usuario no tiene perfil (usuarios muy viejos),
    # se le crea uno en ese momento en lugar de fallar. Devuelve (objeto, fue_creado).
    perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
    return perfil.rol


# Las tres funciones siguientes primero revisan que haya un usuario con sesión
# (is_authenticated es False para un visitante sin token) y después comparan el rol.
# bool(...) asegura que siempre devuelvan True o False.

def es_admin(usuario):
    """True si el usuario inició sesión y es administrador (o superusuario)."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.ADMIN)


def es_tutor(usuario):
    """El tutor puede VER todo (reportes y sugerencias de todos), pero no crear, editar ni borrar."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.TUTOR)


def es_docente(usuario):
    """True si el usuario es docente (puede hacer reportes de conducta)."""
    return bool(usuario and usuario.is_authenticated and rol_de(usuario) == Perfil.DOCENTE)

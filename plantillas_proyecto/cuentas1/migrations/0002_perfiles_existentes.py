"""Da un perfil a los usuarios que ya existían: superusuarios = administrador, los demás = alumno.

Migración de DATOS (no cambia tablas): usa RunPython para ejecutar una función.
Dentro de una migración los modelos se piden con apps.get_model(...) y no con import,
porque así se usa la versión del modelo que existía en ESE momento del historial.

Hace falta porque la señal crear_perfil() solo crea perfiles a usuarios NUEVOS.
"""
from django.db import migrations


def crear_perfiles(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Perfil = apps.get_model('cuentas1', 'Perfil')
    # perfil__isnull=True: usuarios que todavía no tienen perfil
    for usuario in User.objects.filter(perfil__isnull=True):
        Perfil.objects.create(usuario=usuario, rol='admin' if usuario.is_superuser else 'alumno')


class Migration(migrations.Migration):

    dependencies = [
        ('cuentas1', '0001_perfil'),
    ]

    operations = [
        # noop: al deshacer la migración no hay nada que revertir
        migrations.RunPython(crear_perfiles, migrations.RunPython.noop),
    ]

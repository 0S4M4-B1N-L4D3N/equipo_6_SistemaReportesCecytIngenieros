"""Da un perfil a los usuarios que ya existían: superusuarios = administrador, los demás = alumno."""
from django.db import migrations


def crear_perfiles(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Perfil = apps.get_model('cuentas1', 'Perfil')
    for usuario in User.objects.filter(perfil__isnull=True):
        Perfil.objects.create(usuario=usuario, rol='admin' if usuario.is_superuser else 'alumno')


class Migration(migrations.Migration):

    dependencies = [
        ('cuentas1', '0001_perfil'),
    ]

    operations = [
        migrations.RunPython(crear_perfiles, migrations.RunPython.noop),
    ]

"""Copia el nombre que ya tenía cada usuario al nuevo campo "nombre completo"."""
from django.db import migrations


def copiar(apps, schema_editor):
    Perfil = apps.get_model('cuentas1', 'Perfil')
    for perfil in Perfil.objects.select_related('usuario').filter(nombre_completo=''):
        perfil.nombre_completo = perfil.usuario.first_name
        perfil.save(update_fields=['nombre_completo'])


class Migration(migrations.Migration):

    dependencies = [
        ('cuentas1', '0003_datos_escolares'),
    ]

    operations = [
        migrations.RunPython(copiar, migrations.RunPython.noop),
    ]

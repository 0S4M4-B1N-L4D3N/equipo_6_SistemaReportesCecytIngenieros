"""Copia el nombre que ya tenía cada usuario al nuevo campo "nombre completo".

Migración de DATOS (no cambia tablas): usa RunPython para ejecutar una función.
Dentro de una migración los modelos se piden con apps.get_model(...) y no con import,
porque así se usa la versión del modelo que existía en ESE momento del historial.
"""
from django.db import migrations


def copiar(apps, schema_editor):
    Perfil = apps.get_model('cuentas1', 'Perfil')
    # Solo los perfiles con nombre completo vacío; se toma el first_name del usuario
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

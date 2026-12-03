"""Datos iniciales del catálogo: servicios y ubicaciones del campus (los del diseño).

Migración de DATOS (no cambia tablas): usa RunPython para ejecutar una función.
Dentro de una migración los modelos se piden con apps.get_model(...) y no con import,
porque así se usa la versión del modelo que existía en ESE momento del historial.
"""
from django.db import migrations

# (nombre, descripción corta, descripción, icono). La descripción corta y el icono
# los quitó después la migración 0003, pero aquí se quedan porque en este punto aún existían.
SERVICIOS = [
    ('Biblioteca', 'Préstamo de libros y sala de estudio',
     'Préstamo de libros, sala de lectura y cubículos de estudio en equipo.', 'book'),
    ('Laboratorio de cómputo', 'Equipos y software para prácticas',
     'Equipos y software para prácticas de clase: programación, diseño y ofimática.', 'pc-display'),
    ('Enfermería', 'Primeros auxilios y atención básica',
     'Primeros auxilios y atención básica durante el horario escolar.', 'plus-square'),
    ('Orientación educativa', 'Asesoría académica y personal',
     'Asesoría académica, vocacional y personal para alumnos.', 'chat'),
]

# (nombre, dirección, descripción)
UBICACIONES = [
    ('Biblioteca', 'Edificio A, planta baja', 'Sala de lectura, préstamo de libros y cubículos de estudio en equipo.'),
    ('Laboratorio de cómputo', 'Edificio B, segundo piso', 'Equipos para prácticas de programación, diseño y ofimática.'),
    ('Enfermería', 'Edificio A, junto a Dirección', 'Primeros auxilios y atención básica durante el horario escolar.'),
    ('Cafetería', 'Patio central', 'Área de alimentos con mesas techadas y al aire libre.'),
]


def cargar(apps, schema_editor):
    # Se ejecuta con "migrate". get_or_create no duplica si ya existe uno con ese nombre.
    Servicio = apps.get_model('portal', 'Servicio')
    Ubicacion = apps.get_model('portal', 'Ubicacion')
    for nombre, corta, larga, icono in SERVICIOS:
        Servicio.objects.get_or_create(nombre=nombre, defaults={
            'descripcion_corta': corta, 'descripcion': larga, 'icono': icono})
    for nombre, direccion, descripcion in UBICACIONES:
        Ubicacion.objects.get_or_create(nombre=nombre, defaults={
            'direccion': direccion, 'descripcion': descripcion})


def borrar(apps, schema_editor):
    # Se ejecuta si se deshace la migración (migrate portal 0001): quita lo que cargó cargar()
    apps.get_model('portal', 'Servicio').objects.filter(nombre__in=[s[0] for s in SERVICIOS]).delete()
    apps.get_model('portal', 'Ubicacion').objects.filter(nombre__in=[u[0] for u in UBICACIONES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(cargar, borrar),
    ]

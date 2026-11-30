"""Datos iniciales del catálogo: servicios y ubicaciones del campus (los del diseño)."""
from django.db import migrations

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

UBICACIONES = [
    ('Biblioteca', 'Edificio A, planta baja', 'Sala de lectura, préstamo de libros y cubículos de estudio en equipo.'),
    ('Laboratorio de cómputo', 'Edificio B, segundo piso', 'Equipos para prácticas de programación, diseño y ofimática.'),
    ('Enfermería', 'Edificio A, junto a Dirección', 'Primeros auxilios y atención básica durante el horario escolar.'),
    ('Cafetería', 'Patio central', 'Área de alimentos con mesas techadas y al aire libre.'),
]


def cargar(apps, schema_editor):
    Servicio = apps.get_model('portal', 'Servicio')
    Ubicacion = apps.get_model('portal', 'Ubicacion')
    for nombre, corta, larga, icono in SERVICIOS:
        Servicio.objects.get_or_create(nombre=nombre, defaults={
            'descripcion_corta': corta, 'descripcion': larga, 'icono': icono})
    for nombre, direccion, descripcion in UBICACIONES:
        Ubicacion.objects.get_or_create(nombre=nombre, defaults={
            'direccion': direccion, 'descripcion': descripcion})


def borrar(apps, schema_editor):
    apps.get_model('portal', 'Servicio').objects.filter(nombre__in=[s[0] for s in SERVICIOS]).delete()
    apps.get_model('portal', 'Ubicacion').objects.filter(nombre__in=[u[0] for u in UBICACIONES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(cargar, borrar),
    ]

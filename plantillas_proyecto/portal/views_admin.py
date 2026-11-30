"""Páginas de ADMINISTRACIÓN. Solo para superusuarios.

@user_passes_test(es_admin) revisa al usuario antes de entrar a la vista:
si no es superusuario lo manda al panel normal.
"""
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EstadoForm, ServicioForm, UbicacionForm
from .models import Incidencia, Servicio, Sugerencia, Ubicacion


def es_admin(user):
    return user.is_superuser


# ======================= ESTADÍSTICAS =======================

@user_passes_test(es_admin, login_url='panel')
def estadisticas(request):
    metricas = [
        {'nombre': 'Total de usuarios', 'valor': User.objects.count(), 'color': 'primary'},
        {'nombre': 'Total servicios', 'valor': Servicio.objects.count(), 'color': 'success'},
        {'nombre': 'Total incidencias', 'valor': Incidencia.objects.count(), 'color': 'warning'},
        {'nombre': 'Total ubicaciones campus', 'valor': Ubicacion.objects.count(), 'color': 'info'},
        {'nombre': 'Total sugerencias emitidas', 'valor': Sugerencia.objects.count(), 'color': 'danger'},
    ]
    total = sum(m['valor'] for m in metricas)
    return render(request, 'portal/admin/estadisticas.html', {'metricas': metricas, 'total': total, 'seccion': 'estadisticas'})


# ======================= USUARIOS =======================

@user_passes_test(es_admin, login_url='panel')
def usuarios(request):
    return render(request, 'portal/admin/usuarios.html', {'usuarios': User.objects.all(), 'seccion': 'usuarios'})


@user_passes_test(es_admin, login_url='panel')
def usuario_eliminar(request, pk):
    usuario = get_object_or_404(User, pk=pk)
    if request.method == 'POST' and not usuario.is_superuser:   # los administradores no se borran
        usuario.delete()
        messages.success(request, 'Usuario eliminado.')
    return redirect('adm_usuarios')


# ======================= SERVICIOS =======================

@user_passes_test(es_admin, login_url='panel')
def servicios(request):
    return render(request, 'portal/admin/servicios.html', {'servicios': Servicio.objects.all(), 'seccion': 'servicios'})


@user_passes_test(es_admin, login_url='panel')
def servicio_nuevo(request):
    form = ServicioForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Servicio creado.')
        return redirect('adm_servicios')
    return render(request, 'portal/admin/formulario.html', {'form': form, 'titulo': 'Nuevo servicio', 'seccion': 'servicios'})


@user_passes_test(es_admin, login_url='panel')
def servicio_editar(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk)
    form = ServicioForm(request.POST or None, instance=servicio)
    if form.is_valid():
        form.save()
        messages.success(request, 'Servicio actualizado.')
        return redirect('adm_servicios')
    return render(request, 'portal/admin/formulario.html', {'form': form, 'titulo': 'Editar servicio', 'seccion': 'servicios'})


@user_passes_test(es_admin, login_url='panel')
def servicio_eliminar(request, pk):
    if request.method == 'POST':
        get_object_or_404(Servicio, pk=pk).delete()
        messages.success(request, 'Servicio eliminado.')
    return redirect('adm_servicios')


# ======================= PROBLEMAS (incidencias) =======================

@user_passes_test(es_admin, login_url='panel')
def problemas(request):
    return render(request, 'portal/admin/problemas.html', {'incidencias': Incidencia.objects.all(), 'seccion': 'problemas'})


@user_passes_test(es_admin, login_url='panel')
def problema_editar(request, pk):
    incidencia = get_object_or_404(Incidencia, pk=pk)
    form = EstadoForm(request.POST or None, instance=incidencia)
    if form.is_valid():
        form.save()
        messages.success(request, 'Estado actualizado.')
        return redirect('adm_problemas')
    return render(request, 'portal/admin/formulario.html', {'form': form, 'titulo': 'Cambiar estado: ' + incidencia.titulo, 'seccion': 'problemas'})


@user_passes_test(es_admin, login_url='panel')
def problema_eliminar(request, pk):
    if request.method == 'POST':
        get_object_or_404(Incidencia, pk=pk).delete()
        messages.success(request, 'Reporte eliminado.')
    return redirect('adm_problemas')


# ======================= UBICACIONES =======================

@user_passes_test(es_admin, login_url='panel')
def ubicaciones(request):
    return render(request, 'portal/admin/ubicaciones.html', {'ubicaciones': Ubicacion.objects.all(), 'seccion': 'ubicaciones'})


@user_passes_test(es_admin, login_url='panel')
def ubicacion_nueva(request):
    form = UbicacionForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Ubicación creada.')
        return redirect('adm_ubicaciones')
    return render(request, 'portal/admin/formulario.html', {'form': form, 'titulo': 'Nueva ubicación', 'seccion': 'ubicaciones'})


@user_passes_test(es_admin, login_url='panel')
def ubicacion_editar(request, pk):
    ubicacion = get_object_or_404(Ubicacion, pk=pk)
    form = UbicacionForm(request.POST or None, instance=ubicacion)
    if form.is_valid():
        form.save()
        messages.success(request, 'Ubicación actualizada.')
        return redirect('adm_ubicaciones')
    return render(request, 'portal/admin/formulario.html', {'form': form, 'titulo': 'Editar ubicación', 'seccion': 'ubicaciones'})


@user_passes_test(es_admin, login_url='panel')
def ubicacion_eliminar(request, pk):
    if request.method == 'POST':
        get_object_or_404(Ubicacion, pk=pk).delete()
        messages.success(request, 'Ubicación eliminada.')
    return redirect('adm_ubicaciones')


# ======================= SUGERENCIAS =======================

@user_passes_test(es_admin, login_url='panel')
def sugerencias(request):
    return render(request, 'portal/admin/sugerencias.html', {'sugerencias': Sugerencia.objects.all(), 'seccion': 'sugerencias'})


@user_passes_test(es_admin, login_url='panel')
def sugerencia_eliminar(request, pk):
    if request.method == 'POST':
        get_object_or_404(Sugerencia, pk=pk).delete()
        messages.success(request, 'Sugerencia eliminada.')
    return redirect('adm_sugerencias')

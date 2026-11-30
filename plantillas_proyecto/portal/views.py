"""Páginas del ALUMNO. Todas (menos el inicio) piden haber iniciado sesión."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import IncidenciaForm, PerfilForm, SugerenciaForm
from .models import Servicio, Ubicacion


def inicio(request):
    return render(request, 'portal/inicio.html')


@login_required
def panel(request):
    contexto = {
        'num_incidencias': request.user.incidencias.count(),
        'num_sugerencias': request.user.sugerencias.count(),
    }
    return render(request, 'portal/panel.html', contexto)


@login_required
def reportes(request):
    if request.method == 'POST':
        form = IncidenciaForm(request.POST)
        if form.is_valid():
            incidencia = form.save(commit=False)
            incidencia.usuario = request.user      # el reporte es del usuario que inició sesión
            incidencia.save()
            messages.success(request, 'Tu reporte se envió correctamente.')
            return redirect('reportes')
    else:
        form = IncidenciaForm()

    contexto = {
        'form': form,
        'historial': request.user.incidencias.all(),
    }
    return render(request, 'portal/reportes.html', contexto)


@login_required
def sugerencias(request):
    if request.method == 'POST':
        form = SugerenciaForm(request.POST)
        if form.is_valid():
            sugerencia = form.save(commit=False)
            sugerencia.usuario = request.user
            sugerencia.save()
            messages.success(request, '¡Gracias! Tu sugerencia se publicó.')
            return redirect('sugerencias')
    else:
        form = SugerenciaForm()

    contexto = {
        'form': form,
        'mis_ideas': request.user.sugerencias.all(),
    }
    return render(request, 'portal/sugerencias.html', contexto)


@login_required
def perfil(request):
    if request.method == 'POST':
        form = PerfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado.')
            return redirect('perfil')
    else:
        form = PerfilForm(instance=request.user)
    return render(request, 'portal/perfil.html', {'form': form})


@login_required
def servicios(request):
    lista = Servicio.objects.filter(activo=True)

    # Búsqueda: /servicios/?q=texto
    q = request.GET.get('q', '')
    if q:
        lista = lista.filter(nombre__icontains=q)

    return render(request, 'portal/servicios.html', {'servicios': lista, 'q': q})


@login_required
def ubicaciones(request):
    return render(request, 'portal/ubicaciones.html', {'ubicaciones': Ubicacion.objects.all()})

from django import forms
from django.contrib.auth.models import User

from .models import Incidencia, Servicio, Sugerencia, Ubicacion

# Nota: las clases de Bootstrap (form-control, form-select) las agrega
# static/js/script.js a todos los campos, por eso aquí no se repiten.


# ---------------- Alumno ----------------

class IncidenciaForm(forms.ModelForm):
    class Meta:
        model = Incidencia
        fields = ['titulo', 'servicio', 'descripcion', 'ubicacion']
        labels = {'servicio': 'Servicio relacionado'}
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Texto de la primera opción de las listas
        self.fields['servicio'].empty_label = 'Selecciona un servicio'
        self.fields['ubicacion'].empty_label = 'Selecciona una ubicación'


class SugerenciaForm(forms.ModelForm):
    class Meta:
        model = Sugerencia
        fields = ['titulo', 'propuesta']
        widgets = {'propuesta': forms.Textarea(attrs={'rows': 5})}


class PerfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name']
        labels = {'first_name': 'Nombre del titular'}


# ---------------- Administrador ----------------

class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 4})}


class UbicacionForm(forms.ModelForm):
    class Meta:
        model = Ubicacion
        fields = ['nombre', 'direccion', 'descripcion']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 4})}


class EstadoForm(forms.ModelForm):
    class Meta:
        model = Incidencia
        fields = ['estado']

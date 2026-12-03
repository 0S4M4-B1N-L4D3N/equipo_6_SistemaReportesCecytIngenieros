"""Configuración del panel /admin/ de Django para usuarios y perfiles.

Django ya trae una página para administrar usuarios (UserAdmin). Aquí se reemplaza
por una versión que además muestra el Perfil (rol y datos escolares) dentro de
cada usuario, y agrega la columna "rol" a la lista.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Perfil


class PerfilInline(admin.StackedInline):
    """Muestra el perfil (rol y datos escolares) dentro de la página de cada usuario."""
    # Un "inline" es un formulario de otro modelo que aparece dentro de la página de edición.
    # StackedInline lo muestra en forma de lista vertical de campos.
    model = Perfil
    can_delete = False       # el perfil no se puede borrar por separado (se borra con el usuario)


# En /admin/ el rol se ve y se cambia dentro de cada usuario
# Primero se quita el registro original de User para poder registrarlo de nuevo con UsuarioAdmin.
admin.site.unregister(User)


@admin.register(User)          # equivale a admin.site.register(User, UsuarioAdmin)
class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]
    # Columnas de la lista de usuarios. 'rol' no es un campo de User: es el método de abajo.
    list_display = ('username', 'first_name', 'email', 'rol', 'is_superuser')

    @admin.display(description='rol')      # título de la columna
    def rol(self, obj):
        # hasattr evita un error si un usuario muy viejo todavía no tiene perfil
        return obj.perfil.get_rol_display() if hasattr(obj, 'perfil') else '—'

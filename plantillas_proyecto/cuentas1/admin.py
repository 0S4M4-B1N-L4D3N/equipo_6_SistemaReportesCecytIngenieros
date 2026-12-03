"""Configuración del panel /admin/ de Django para usuarios y perfiles."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Perfil


class PerfilInline(admin.StackedInline):
    """Muestra el perfil (rol y datos escolares) dentro de la página de cada usuario."""
    model = Perfil
    can_delete = False


# En /admin/ el rol se ve y se cambia dentro de cada usuario
admin.site.unregister(User)


@admin.register(User)
class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]
    list_display = ('username', 'first_name', 'email', 'rol', 'is_superuser')

    @admin.display(description='rol')
    def rol(self, obj):
        return obj.perfil.get_rol_display() if hasattr(obj, 'perfil') else '—'

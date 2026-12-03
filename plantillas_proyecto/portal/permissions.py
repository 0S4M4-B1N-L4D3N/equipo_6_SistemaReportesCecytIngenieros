"""Permisos de la API. DRF los revisa antes de ejecutar cada vista.

Si un permiso devuelve False, la API responde 403 con el texto de "message".
Se combinan en get_permissions() de cada ViewSet (portal/api.py).

CÓMO FUNCIONA
-------------
Una clase de permiso tiene el método has_permission(request, view), que devuelve
True (dejar pasar) o False (bloquear). Cuando una vista tiene varios permisos en
una lista, TODOS tienen que devolver True.

SAFE_METHODS = ("GET", "HEAD", "OPTIONS"): métodos que solo LEEN, no cambian nada.
"""
from rest_framework.permissions import SAFE_METHODS, BasePermission

from cuentas1.models import es_admin, es_docente, es_tutor


class EsAdmin(BasePermission):
    """Solo administradores (rol "admin" o superusuario de Django)."""

    def has_permission(self, request, view):
        # request.user es el usuario del token (o un anónimo si no mandó token)
        return es_admin(request.user)


class LecturaOAdmin(BasePermission):
    """Cualquier usuario con sesión puede LEER (GET); solo el administrador puede crear, editar o borrar."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            # Leer: basta con haber iniciado sesión
            return bool(request.user and request.user.is_authenticated)
        # POST, PUT, PATCH o DELETE: solo el administrador
        return es_admin(request.user)


class NoEsTutor(BasePermission):
    """Las cuentas de tutor son de solo lectura: pueden hacer GET, pero no crear, editar ni borrar."""
    # message: texto que DRF manda en {"detail": ...} cuando este permiso devuelve False
    message = 'Las cuentas de tutor son de solo lectura.'

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False                     # sin sesión -> DRF responde 401
        # Deja pasar si solo es lectura, o si no es tutor (alumno, docente o admin pueden crear)
        return request.method in SAFE_METHODS or not es_tutor(request.user)


class DocenteOAdmin(BasePermission):
    """Docentes y administradores (por ejemplo, para hacer reportes de conducta)."""
    message = 'Solo los docentes pueden hacer reportes de conducta.'

    def has_permission(self, request, view):
        return es_docente(request.user) or es_admin(request.user)

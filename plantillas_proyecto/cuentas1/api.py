"""Registro, inicio y cierre de sesión con Token de Django REST Framework.

Al iniciar sesión, Django devuelve un token. React lo guarda y lo manda en cada
petición en el encabezado:   Authorization: Token <token>
"""
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Perfil, es_tutor
from .serializers import DatosPerfilSerializer, LoginSerializer, PerfilSerializer, RegistroSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def registro(request):
    """POST /api/auth/registro/ — crea una cuenta de alumno. No necesita sesión."""
    serializer = RegistroSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({'detail': 'Cuenta creada. Ya puedes iniciar sesión.'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """POST /api/auth/login/ — recibe {correo, contrasena} y devuelve {token, usuario}."""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    usuario = serializer.validated_data['usuario']
    token, _ = Token.objects.get_or_create(user=usuario)
    return Response({'token': token.key, 'usuario': PerfilSerializer(usuario).data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """POST /api/auth/logout/ — cierra la sesión borrando el token."""
    # Borrar el token: aunque alguien lo haya copiado, ya no sirve.
    request.auth.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def perfil(request):
    """GET /api/auth/perfil/   — datos del usuario que inició sesión.
    PATCH /api/auth/perfil/ — cambia nombre completo, número de control, CURP o C.C.T.
    Los tutores no pueden cambiar nada (403)."""
    if request.method == 'PATCH':
        if es_tutor(request.user):
            return Response({'detail': 'Las cuentas de tutor son de solo lectura.'}, status=status.HTTP_403_FORBIDDEN)
        perfil, _ = Perfil.objects.get_or_create(usuario=request.user)
        serializer = DatosPerfilSerializer(perfil, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        request.user.refresh_from_db()
        return Response(PerfilSerializer(request.user).data)
    return Response(PerfilSerializer(request.user).data)

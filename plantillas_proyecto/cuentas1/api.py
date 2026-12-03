"""Registro, inicio y cierre de sesión con Token de Django REST Framework.

Al iniciar sesión, Django devuelve un token. React lo guarda y lo manda en cada
petición en el encabezado:   Authorization: Token <token>

CÓMO FUNCIONA EL TOKEN
----------------------
- La tabla authtoken_token guarda un token (texto aleatorio de 40 caracteres) por usuario.
- En cada petición, TokenAuthentication (ver REST_FRAMEWORK en settings.py) lee el
  encabezado, busca el token y pone al dueño en request.user.
- Si el token no existe, request.user es un usuario anónimo y las vistas que piden
  IsAuthenticated responden 401.
- Al cerrar sesión se borra el token, así que deja de funcionar para siempre.

Estas vistas son funciones con decoradores de DRF:
  @api_view([...])            -> métodos HTTP permitidos (otros responden 405)
  @permission_classes([...])  -> quién puede entrar (AllowAny = cualquiera, IsAuthenticated = con token)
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
    serializer = RegistroSerializer(data=request.data)   # request.data = el JSON que mandó React
    serializer.is_valid(raise_exception=True)            # si hay errores responde 400 y aquí se detiene
    serializer.save()                                    # llama a RegistroSerializer.create()
    return Response({'detail': 'Cuenta creada. Ya puedes iniciar sesión.'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """POST /api/auth/login/ — recibe {correo, contrasena} y devuelve {token, usuario}."""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)            # correo o contraseña mal -> 400
    usuario = serializer.validated_data['usuario']
    # get_or_create: si el usuario ya tenía un token (sesión abierta en otro navegador) se reutiliza
    token, _ = Token.objects.get_or_create(user=usuario)
    return Response({'token': token.key, 'usuario': PerfilSerializer(usuario).data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """POST /api/auth/logout/ — cierra la sesión borrando el token."""
    # request.auth es el objeto Token con el que llegó la petición.
    # Borrar el token: aunque alguien lo haya copiado, ya no sirve.
    request.auth.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)   # 204 = todo bien, sin cuerpo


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
        # Pasar el objeto + data = editar ese perfil. partial=True: solo se cambian los campos enviados.
        # El correo y el rol no están en DatosPerfilSerializer, así que no se pueden cambiar aquí.
        serializer = DatosPerfilSerializer(perfil, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        request.user.refresh_from_db()       # recarga el usuario: Perfil.save() pudo cambiar su first_name
        return Response(PerfilSerializer(request.user).data)
    # GET: React lo pide al abrir el sitio para tener los datos y el rol actualizados
    return Response(PerfilSerializer(request.user).data)

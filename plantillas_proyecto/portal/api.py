"""Vistas de la API del portal (Django REST Framework).

Todas piden haber iniciado sesión (token). Ver REST_FRAMEWORK en settings.py.

Cada ViewSet decide dos cosas según el rol del usuario:
  get_queryset()   -> QUÉ registros puede ver
  get_permissions() -> QUÉ acciones puede hacer (crear, borrar, cambiar estado...)
La tabla completa de permisos por rol está en docs/03-roles-y-permisos.md.

CÓMO FUNCIONA UN VIEWSET
------------------------
Un ViewSet agrupa varias acciones sobre un mismo modelo. El router (portal/urls.py)
conecta cada método HTTP con una acción:

    GET    /api/incidencias/        -> list      (lista)
    POST   /api/incidencias/        -> create    (crear)
    GET    /api/incidencias/<id>/   -> retrieve  (uno)
    PATCH  /api/incidencias/<id>/   -> partial_update
    DELETE /api/incidencias/<id>/   -> destroy   (borrar)

- ModelViewSet trae TODAS las acciones.
- GenericViewSet + mixins trae solo las que se agregan (ListModelMixin = list, etc.).
  Así, por ejemplo, nadie puede editar un reporte porque IncidenciaViewSet no tiene UpdateModelMixin.
- @action(detail=True) agrega una acción extra: /api/incidencias/<id>/estado/

Orden en que DRF atiende una petición:
    1. autenticación (token -> request.user)
    2. get_permissions()  -> si alguno devuelve False: 401 (sin sesión) o 403 (sin permiso)
    3. get_queryset()     -> registros visibles; un <id> fuera de esta lista da 404
    4. la acción (list, create...) con su serializer
"""
from django.contrib.auth.models import User
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from cuentas1.models import Perfil, es_admin, es_docente, es_tutor, rol_de

from .models import Incidencia, ReporteConducta, Servicio, Sugerencia, Ubicacion
from .permissions import DocenteOAdmin, EsAdmin, LecturaOAdmin, NoEsTutor
from .serializers import (AlumnoSerializer, EstadoSerializer, IncidenciaSerializer, NuevoUsuarioSerializer,
                          ReporteConductaSerializer, RolSerializer, ServicioSerializer, SugerenciaSerializer,
                          UbicacionSerializer, UsuarioSerializer)


class ServicioViewSet(viewsets.ModelViewSet):
    """/api/servicios/  · alumno: lee los activos · admin: lee todos y puede crear/editar/borrar.
    Búsqueda: /api/servicios/?q=texto"""
    serializer_class = ServicioSerializer
    permission_classes = [LecturaOAdmin]      # GET para todos con sesión; lo demás solo admin

    def get_queryset(self):
        lista = Servicio.objects.order_by('id')
        # Los servicios desactivados solo los ve el administrador (para poder reactivarlos)
        if not es_admin(self.request.user):
            lista = lista.filter(activo=True)
        # query_params = lo que va después del "?" en la dirección
        q = self.request.query_params.get('q')
        if q:
            # icontains: "contiene", sin importar mayúsculas/minúsculas (SQL LIKE '%texto%')
            lista = lista.filter(nombre__icontains=q)
        return lista


class UbicacionViewSet(viewsets.ModelViewSet):
    """/api/ubicaciones/  · todos leen · admin crea/edita/borra."""
    queryset = Ubicacion.objects.order_by('id')     # sin filtros por rol: todos ven todas
    serializer_class = UbicacionSerializer
    permission_classes = [LecturaOAdmin]


class IncidenciaViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin,
                        mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """/api/incidencias/
    - alumno / docente: ve y crea SOLO sus reportes
    - tutor: ve TODOS los reportes, sin crear ni modificar
    - admin: ve todos, cambia el estado (PATCH /api/incidencias/<id>/estado/) y borra"""
    serializer_class = IncidenciaSerializer

    def get_queryset(self):
        # select_related trae el usuario, el servicio y la ubicación en la misma consulta SQL
        # (sin esto se haría una consulta extra por cada reporte de la lista)
        lista = Incidencia.objects.select_related('usuario', 'servicio', 'ubicacion')
        if es_admin(self.request.user) or es_tutor(self.request.user):
            return lista
        # Alumno o docente: solo los suyos. Si pide el <id> de un reporte ajeno, recibe 404.
        return lista.filter(usuario=self.request.user)

    def get_permissions(self):
        # self.action dice qué acción se está pidiendo ('list', 'create', 'destroy', 'estado'...)
        if self.action in ('destroy', 'estado'):
            return [EsAdmin()]
        # Leer o crear: cualquiera con sesión, pero el tutor solo puede leer
        return [IsAuthenticated(), NoEsTutor()]

    def perform_create(self, serializer):
        # El usuario lo pone el servidor, no el formulario. Todo reporte nuevo empieza "pendiente".
        serializer.save(usuario=self.request.user)

    @action(detail=True, methods=['patch'])       # detail=True: la ruta lleva <id>
    def estado(self, request, pk=None):
        """PATCH /api/incidencias/<id>/estado/ — el administrador cambia el estado del reporte."""
        incidencia = self.get_object()             # busca el <id> dentro de get_queryset() (o 404)
        datos = EstadoSerializer(data=request.data)
        datos.is_valid(raise_exception=True)       # estado inválido -> 400
        incidencia.estado = datos.validated_data['estado']
        incidencia.save(update_fields=['estado'])
        return Response(IncidenciaSerializer(incidencia).data)


class SugerenciaViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin,
                        viewsets.GenericViewSet):
    """/api/sugerencias/  · alumno / docente: ve y crea las suyas · tutor: ve todas · admin: ve todas y borra."""
    serializer_class = SugerenciaSerializer

    # Misma lógica que IncidenciaViewSet: cada quien ve lo suyo; tutor y admin ven todo
    def get_queryset(self):
        lista = Sugerencia.objects.select_related('usuario')
        if es_admin(self.request.user) or es_tutor(self.request.user):
            return lista
        return lista.filter(usuario=self.request.user)

    def get_permissions(self):
        if self.action == 'destroy':
            return [EsAdmin()]
        return [IsAuthenticated(), NoEsTutor()]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class UsuarioViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.GenericViewSet):
    """/api/usuarios/  · solo administradores
    - GET: lista de usuarios con su rol
    - POST: crear una cuenta con rol (alumno, docente, tutor o administrador)
    - PATCH /api/usuarios/<id>/rol/: cambiar el tipo de cuenta
    - DELETE: borrar (los administradores no se pueden borrar)"""
    queryset = User.objects.select_related('perfil').order_by('date_joined')   # los más antiguos primero
    permission_classes = [EsAdmin]               # todas las acciones de este ViewSet son solo de admin

    def get_serializer_class(self):
        # Para crear se piden más datos (contraseña, rol...) que los que se muestran en la lista
        return NuevoUsuarioSerializer if self.action == 'create' else UsuarioSerializer

    def create(self, request, *args, **kwargs):
        # Se reescribe create() para RESPONDER con UsuarioSerializer (sin la contraseña)
        # en lugar de devolver lo que se recibió.
        serializer = NuevoUsuarioSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        usuario = self.get_object()
        # Protección: así nunca se queda el sistema sin administradores por accidente
        if es_admin(usuario):
            return Response({'detail': 'Los administradores no se pueden eliminar.'}, status=status.HTTP_400_BAD_REQUEST)
        usuario.delete()            # CASCADE: también se borran su perfil, reportes y sugerencias
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['patch'])
    def rol(self, request, pk=None):
        """PATCH /api/usuarios/<id>/rol/ — cambia el tipo de cuenta (no el propio ni el de un superusuario)."""
        usuario = self.get_object()
        # No te puedes quitar tu propio rol de admin (te quedarías fuera del panel)
        if usuario == request.user:
            return Response({'detail': 'No puedes cambiar tu propio tipo de cuenta.'}, status=status.HTTP_400_BAD_REQUEST)
        # rol_de() siempre trata al superusuario como admin, así que cambiarle el rol no tendría efecto
        if usuario.is_superuser:
            return Response({'detail': 'Un superusuario de Django siempre es administrador.'}, status=status.HTTP_400_BAD_REQUEST)
        datos = RolSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        perfil, _ = Perfil.objects.get_or_create(usuario=usuario)
        perfil.rol = datos.validated_data['rol']
        perfil.save()
        return Response(UsuarioSerializer(usuario).data)


class ReporteConductaViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin,
                             mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """/api/conducta/  · reportes de comportamiento que los docentes hacen de sus alumnos
    - docente: crea reportes y ve (y puede borrar) los que él hizo
    - alumno: ve los reportes que le hicieron
    - tutor: ve todos, sin modificar
    - admin: ve todos y puede borrar"""
    serializer_class = ReporteConductaSerializer

    def get_queryset(self):
        usuario = self.request.user
        lista = ReporteConducta.objects.select_related('alumno', 'docente')
        if es_admin(usuario) or es_tutor(usuario):
            return lista
        if es_docente(usuario):
            # Solo los que él hizo. Por eso un docente no puede borrar el reporte de otro: le da 404.
            return lista.filter(docente=usuario)
        return lista.filter(alumno=usuario)      # alumno: los que recibió

    def get_permissions(self):
        if self.action in ('create', 'destroy'):
            return [IsAuthenticated(), DocenteOAdmin()]
        return [IsAuthenticated()]               # ver: cualquiera con sesión (get_queryset filtra)

    def perform_create(self, serializer):
        # El docente es quien hace la petición: nadie puede hacer un reporte a nombre de otro
        serializer.save(docente=self.request.user)


# ---------------------------------------------------------------------------
# Vistas sueltas (funciones). No son ViewSets porque solo responden a GET.
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([DocenteOAdmin])
def alumnos(request):
    """/api/alumnos/  · lista de alumnos para que el docente elija a quién reportar."""
    # Se filtra en Python con rol_de() para que la regla "superusuario = admin" se respete
    lista = [u for u in User.objects.select_related('perfil').order_by('first_name', 'username')
             if rol_de(u) == Perfil.ALUMNO]
    return Response(AlumnoSerializer(lista, many=True).data)     # many=True: es una lista


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resumen(request):
    """/api/resumen/  · contadores del panel (el tutor ve los totales de todos los alumnos)."""
    usuario = request.user
    if es_tutor(usuario):
        return Response({'incidencias': Incidencia.objects.count(), 'sugerencias': Sugerencia.objects.count(),
                         'conducta': ReporteConducta.objects.count()})
    # usuario.incidencias / .sugerencias existen gracias al related_name de los modelos
    return Response({
        'incidencias': usuario.incidencias.count(),
        'sugerencias': usuario.sugerencias.count(),
        # docente: reportes que hizo · alumno: reportes que recibió · admin: todos
        'conducta': (ReporteConducta.objects.count() if es_admin(usuario)
                     else usuario.reportes_hechos.count() if es_docente(usuario)
                     else usuario.reportes_recibidos.count()),
    })


@api_view(['GET'])
@permission_classes([EsAdmin])
def estadisticas(request):
    """/api/estadisticas/  · totales del panel de administración."""
    # Empieza todos los roles en 0: {'alumno': 0, 'docente': 0, 'tutor': 0, 'admin': 0}
    por_rol = {valor: 0 for valor, _ in Perfil.ROLES}
    for usuario in User.objects.select_related('perfil'):
        por_rol[rol_de(usuario)] += 1
    return Response({
        'usuarios': User.objects.count(),        # .count() hace un SELECT COUNT(*) (no trae los registros)
        'por_rol': por_rol,
        'servicios': Servicio.objects.count(),
        'incidencias': Incidencia.objects.count(),
        'ubicaciones': Ubicacion.objects.count(),
        'sugerencias': Sugerencia.objects.count(),
        'conducta': ReporteConducta.objects.count(),
    })

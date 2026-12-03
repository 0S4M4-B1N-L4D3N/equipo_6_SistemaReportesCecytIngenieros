"""Serializers del portal: convierten los modelos a JSON y validan el JSON que llega de React.

Los campos *_nombre y *_display son solo de lectura: sirven para que React muestre
textos ("Cafetería", "En proceso") en lugar de números o claves internas.

CÓMO FUNCIONA
-------------
- Al LEER:   IncidenciaSerializer(objeto).data  -> dict con los campos de "fields"
- Al CREAR:  IncidenciaSerializer(data=json)    -> is_valid() -> save()
             La vista agrega datos que no vienen del formulario con save(usuario=...).
- read_only_fields: se devuelven en la respuesta pero se ignoran si React los manda
  (así nadie puede, por ejemplo, crear un reporte ya "resuelto").
- Un ForeignKey (servicio, ubicacion, alumno) se manda y se recibe como id (número).
  DRF revisa solo que ese id exista; si no, responde 400 "Clave primaria inválida".
"""
from django.contrib.auth.models import User
from rest_framework import serializers

from cuentas1.models import Perfil, rol_de
from cuentas1.serializers import DatosPerfilSerializer     # se reutiliza para validar CURP, etc.

from .models import Incidencia, ReporteConducta, Servicio, Sugerencia, Ubicacion


class ServicioSerializer(serializers.ModelSerializer):
    """Servicio completo (el administrador puede editar todos los campos)."""
    class Meta:
        model = Servicio
        fields = ['id', 'nombre', 'descripcion', 'activo']


class UbicacionSerializer(serializers.ModelSerializer):
    """Ubicación completa."""
    class Meta:
        model = Ubicacion
        fields = ['id', 'nombre', 'direccion', 'descripcion']


class IncidenciaSerializer(serializers.ModelSerializer):
    """Reporte de problema. Al crear se mandan titulo, descripcion, servicio (id) y ubicacion (id)."""
    # Campos de solo lectura para mostrar nombres en lugar de números
    usuario_nombre = serializers.SerializerMethodField()            # lo calcula get_usuario_nombre()
    # source='servicio.nombre' sigue la relación; default=None por si el servicio se borró (SET_NULL)
    servicio_nombre = serializers.CharField(source='servicio.nombre', read_only=True, default=None)
    ubicacion_nombre = serializers.CharField(source='ubicacion.nombre', read_only=True, default=None)
    # get_estado_display lo crea Django por tener choices: 'en_proceso' -> 'En proceso'
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Incidencia
        fields = ['id', 'titulo', 'descripcion', 'servicio', 'servicio_nombre', 'ubicacion', 'ubicacion_nombre',
                  'estado', 'estado_display', 'fecha', 'usuario_nombre']
        # El estado solo lo cambia el administrador (acción "estado" de la vista)
        read_only_fields = ['estado', 'fecha']
        # En el modelo pueden ser null (por SET_NULL), pero al CREAR un reporte son obligatorios
        extra_kwargs = {'servicio': {'required': True, 'allow_null': False},
                        'ubicacion': {'required': True, 'allow_null': False}}

    def get_usuario_nombre(self, obj):
        return obj.usuario.first_name or obj.usuario.username

    def validate_servicio(self, servicio):
        # Aquí "servicio" ya es el objeto Servicio (DRF lo buscó por su id)
        if not servicio.activo:
            raise serializers.ValidationError('Ese servicio no está disponible.')
        return servicio


class EstadoSerializer(serializers.Serializer):
    """Cuerpo de PATCH /api/incidencias/<id>/estado/ → {\"estado\": \"pendiente\" | \"en_proceso\" | \"resuelto\"}."""
    # ChoiceField rechaza cualquier valor que no esté en la lista (400)
    estado = serializers.ChoiceField(choices=Incidencia.ESTADOS)


class SugerenciaSerializer(serializers.ModelSerializer):
    """Sugerencia. Al crear se mandan titulo y propuesta; el autor lo pone el servidor."""
    usuario_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Sugerencia
        fields = ['id', 'titulo', 'propuesta', 'fecha', 'usuario_nombre']
        read_only_fields = ['fecha']

    def get_usuario_nombre(self, obj):
        return obj.usuario.first_name or obj.usuario.username


class UsuarioSerializer(serializers.ModelSerializer):
    """Lista de usuarios para el panel de administración."""
    # Varios campos vienen del Perfil (source='perfil.xxx') aunque el modelo base es User
    nombre = serializers.CharField(source='first_name')
    rol = serializers.SerializerMethodField()
    rol_display = serializers.SerializerMethodField()
    es_superusuario = serializers.BooleanField(source='is_superuser')
    numero_control = serializers.CharField(source='perfil.numero_control', default=None)
    curp = serializers.CharField(source='perfil.curp', default=None)
    cct = serializers.CharField(source='perfil.cct', default='')

    class Meta:
        model = User
        fields = ['id', 'nombre', 'email', 'username', 'rol', 'rol_display', 'es_superusuario', 'date_joined',
                  'numero_control', 'curp', 'cct']
        read_only_fields = fields          # este serializer solo se usa para leer

    def get_rol(self, obj):
        return rol_de(obj)

    def get_rol_display(self, obj):
        return dict(Perfil.ROLES)[rol_de(obj)]      # convierte la lista de pares en dict: {'alumno': 'Alumno', ...}


class RolSerializer(serializers.Serializer):
    """Cuerpo de PATCH /api/usuarios/<id>/rol/ → {\"rol\": \"alumno\" | \"docente\" | \"tutor\" | \"admin\"}."""
    rol = serializers.ChoiceField(choices=Perfil.ROLES)


class NuevoUsuarioSerializer(serializers.Serializer):
    """El administrador crea una cuenta, elige su tipo y puede llenar sus datos escolares."""
    # Igual que RegistroSerializer (cuentas1) pero con "rol" y "cct"
    nombre_completo = serializers.CharField(max_length=200)
    email = serializers.EmailField()
    contrasena = serializers.CharField(min_length=8, write_only=True)
    rol = serializers.ChoiceField(choices=Perfil.ROLES)
    numero_control = serializers.CharField(required=False, allow_blank=True)
    curp = serializers.CharField(required=False, allow_blank=True)
    cct = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, email):
        email = email.lower()
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError('Ya existe una cuenta con ese correo.')
        return email

    def validate(self, datos):
        # Los datos escolares los valida DatosPerfilSerializer (formato y que no se repitan)
        perfil = DatosPerfilSerializer(data={campo: datos.get(campo, '') for campo in
                                             ('nombre_completo', 'numero_control', 'curp', 'cct')})
        perfil.is_valid(raise_exception=True)
        datos['perfil'] = perfil.validated_data
        return datos

    def create(self, datos):
        usuario = User.objects.create_user(username=datos['email'], email=datos['email'], password=datos['contrasena'])
        perfil = usuario.perfil                     # el perfil se crea solo al crear el usuario
        perfil.rol = datos['rol']                   # a diferencia del registro, aquí sí se elige el rol
        for campo, valor in datos['perfil'].items():
            setattr(perfil, campo, valor)
        perfil.save()
        usuario.refresh_from_db()                   # recarga first_name, que cambió Perfil.save()
        return usuario


def nombre_de(usuario):
    """Nombre para mostrar: el nombre completo o, si no tiene, su usuario."""
    return usuario.first_name or usuario.username


class ReporteConductaSerializer(serializers.ModelSerializer):
    """Reporte de comportamiento. El docente es el usuario que lo crea (no se elige)."""
    # "docente" no está en fields: no se puede mandar, lo pone la vista con save(docente=...)
    alumno_nombre = serializers.SerializerMethodField()
    docente_nombre = serializers.SerializerMethodField()
    gravedad_display = serializers.CharField(source='get_gravedad_display', read_only=True)

    class Meta:
        model = ReporteConducta
        fields = ['id', 'alumno', 'alumno_nombre', 'docente_nombre', 'asunto', 'descripcion',
                  'gravedad', 'gravedad_display', 'fecha']
        read_only_fields = ['fecha']

    def get_alumno_nombre(self, obj):
        return nombre_de(obj.alumno)

    def get_docente_nombre(self, obj):
        return nombre_de(obj.docente)

    def validate_alumno(self, alumno):
        # "alumno" llega como id; DRF ya lo convirtió en el User. Aquí se revisa que su rol sea alumno
        # (sin esto, un docente podría "reportar" a otro docente o a un administrador).
        if rol_de(alumno) != Perfil.ALUMNO:
            raise serializers.ValidationError('Solo se pueden hacer reportes de cuentas de alumno.')
        return alumno


class AlumnoSerializer(serializers.ModelSerializer):
    """Lista corta de alumnos para elegir a quién se le hace un reporte."""
    # Solo los datos necesarios para la lista desplegable (no se manda CURP ni nada privado)
    nombre = serializers.SerializerMethodField()
    numero_control = serializers.CharField(source='perfil.numero_control', default=None)

    class Meta:
        model = User
        fields = ['id', 'nombre', 'email', 'numero_control']

    def get_nombre(self, obj):
        return nombre_de(obj)

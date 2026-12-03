"""Serializers de cuentas: convierten JSON <-> modelos y validan lo que llega de React.

- DatosPerfilSerializer: valida y guarda los datos escolares del perfil.
- RegistroSerializer:    crea una cuenta nueva (POST /api/auth/registro/).
- LoginSerializer:       revisa correo y contraseña (POST /api/auth/login/).
- PerfilSerializer:      lo que React recibe del usuario que inició sesión.
"""
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Perfil, es_admin, rol_de


class DatosPerfilSerializer(serializers.ModelSerializer):
    """Nombre completo, número de control, CURP y C.C.T.
    Revisa el formato (validadores del modelo) y que el número de control y la CURP no se repitan."""

    class Meta:
        model = Perfil
        fields = ['nombre_completo', 'numero_control', 'curp', 'cct']
        extra_kwargs = {'nombre_completo': {'required': False}}

    def to_internal_value(self, data):
        # Se aceptan en minúsculas y con espacios: se guardan limpios y en mayúsculas
        data = data.copy() if hasattr(data, 'copy') else dict(data)
        for campo in ('numero_control', 'curp', 'cct'):
            if campo in data:
                valor = (data[campo] or '').strip().upper()
                data[campo] = valor or (None if campo != 'cct' else '')
        return super().to_internal_value(data)

    def validate_nombre_completo(self, valor):
        if not valor.strip():
            raise serializers.ValidationError('Escribe tu nombre completo.')
        return valor


class RegistroSerializer(serializers.Serializer):
    """Crea una cuenta nueva desde la página de registro.
    Las cuentas que se registran solas siempre son de alumno; el administrador cambia el rol."""
    nombre_completo = serializers.CharField(max_length=200)
    email = serializers.EmailField()
    contrasena = serializers.CharField(min_length=8, write_only=True)
    numero_control = serializers.CharField(required=False, allow_blank=True)
    curp = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, email):
        email = email.lower()
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError('Ya existe una cuenta con ese correo.')
        return email

    def validate(self, datos):
        # Formato y que no se repitan: los revisa el serializer del perfil
        perfil = DatosPerfilSerializer(data={'nombre_completo': datos['nombre_completo'],
                                             'numero_control': datos.get('numero_control', ''),
                                             'curp': datos.get('curp', '')})
        perfil.is_valid(raise_exception=True)
        datos['perfil'] = perfil.validated_data
        return datos

    def create(self, datos):
        # El correo se guarda también como nombre de usuario: así se inicia sesión con el correo.
        usuario = User.objects.create_user(username=datos['email'], email=datos['email'],
                                           password=datos['contrasena'])
        for campo, valor in datos['perfil'].items():     # el perfil se crea solo al crear el usuario
            setattr(usuario.perfil, campo, valor)
        usuario.perfil.save()
        return usuario


class LoginSerializer(serializers.Serializer):
    """Revisa correo y contraseña con authenticate() de Django."""
    correo = serializers.CharField()          # correo (o nombre de usuario del administrador)
    contrasena = serializers.CharField(write_only=True)

    def validate(self, datos):
        usuario = authenticate(username=datos['correo'].strip(), password=datos['contrasena'])
        if usuario is None:
            raise serializers.ValidationError('Correo o contraseña incorrectos.')
        datos['usuario'] = usuario
        return datos


class PerfilSerializer(serializers.ModelSerializer):
    """Datos del usuario que inició sesión (solo lectura; para editar se usa DatosPerfilSerializer)."""
    nombre = serializers.CharField(source='first_name', read_only=True)
    rol = serializers.SerializerMethodField()
    rol_display = serializers.SerializerMethodField()
    es_admin = serializers.SerializerMethodField()
    nombre_completo = serializers.CharField(source='perfil.nombre_completo', read_only=True)
    numero_control = serializers.CharField(source='perfil.numero_control', read_only=True, default=None)
    curp = serializers.CharField(source='perfil.curp', read_only=True, default=None)
    cct = serializers.CharField(source='perfil.cct', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'nombre', 'email', 'username', 'rol', 'rol_display', 'es_admin',
                  'nombre_completo', 'numero_control', 'curp', 'cct']
        read_only_fields = fields

    def get_rol(self, obj):
        return rol_de(obj)

    def get_rol_display(self, obj):
        return dict(Perfil.ROLES)[rol_de(obj)]

    def get_es_admin(self, obj):
        return es_admin(obj)

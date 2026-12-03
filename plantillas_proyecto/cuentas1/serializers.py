"""Serializers de cuentas: convierten JSON <-> modelos y validan lo que llega de React.

- DatosPerfilSerializer: valida y guarda los datos escolares del perfil.
- RegistroSerializer:    crea una cuenta nueva (POST /api/auth/registro/).
- LoginSerializer:       revisa correo y contraseña (POST /api/auth/login/).
- PerfilSerializer:      lo que React recibe del usuario que inició sesión.

CÓMO FUNCIONA UN SERIALIZER
---------------------------
    s = RegistroSerializer(data=request.data)   # 1. recibe el JSON de React
    s.is_valid(raise_exception=True)            # 2. valida; si algo falla responde 400 {campo: [error]}
    s.save()                                    # 3. llama a create() con los datos ya limpios
Para respuestas se hace al revés: PerfilSerializer(usuario).data convierte el objeto en un dict (JSON).

Orden de las validaciones dentro de is_valid():
    to_internal_value()  -> convierte y revisa cada campo (tipo, largo, requerido)
    validate_<campo>()   -> reglas extra de UN campo
    validate()           -> reglas que necesitan VARIOS campos juntos
"""
from django.contrib.auth import authenticate      # revisa usuario + contraseña contra la base de datos
from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Perfil, es_admin, rol_de


class DatosPerfilSerializer(serializers.ModelSerializer):
    """Nombre completo, número de control, CURP y C.C.T.
    Revisa el formato (validadores del modelo) y que el número de control y la CURP no se repitan."""

    # Un ModelSerializer arma sus campos a partir del modelo: toma el largo máximo, los
    # validadores (validar_curp...) y la regla unique de Perfil sin tener que repetirlos aquí.
    class Meta:
        model = Perfil
        fields = ['nombre_completo', 'numero_control', 'curp', 'cct']
        extra_kwargs = {'nombre_completo': {'required': False}}     # en PATCH se puede mandar solo un campo

    def to_internal_value(self, data):
        # Se aceptan en minúsculas y con espacios: se guardan limpios y en mayúsculas
        # Se limpian ANTES de validar, si no "15ect0001k" fallaría la expresión regular (que pide A-Z).
        # request.data puede ser inmutable (QueryDict), por eso se trabaja sobre una copia.
        data = data.copy() if hasattr(data, 'copy') else dict(data)
        for campo in ('numero_control', 'curp', 'cct'):
            if campo in data:
                valor = (data[campo] or '').strip().upper()
                # Vacío -> None (para que unique no choque) excepto cct, que no admite None
                data[campo] = valor or (None if campo != 'cct' else '')
        return super().to_internal_value(data)

    def validate_nombre_completo(self, valor):
        # "   " pasaría la validación normal de CharField, por eso se revisa aparte
        if not valor.strip():
            raise serializers.ValidationError('Escribe tu nombre completo.')
        return valor


class RegistroSerializer(serializers.Serializer):
    """Crea una cuenta nueva desde la página de registro.
    Las cuentas que se registran solas siempre son de alumno; el administrador cambia el rol."""
    # No hay campo "rol": si alguien lo manda en el JSON, DRF lo ignora.
    nombre_completo = serializers.CharField(max_length=200)
    email = serializers.EmailField()                              # revisa que tenga formato de correo
    contrasena = serializers.CharField(min_length=8, write_only=True)   # write_only: nunca se devuelve
    numero_control = serializers.CharField(required=False, allow_blank=True)
    curp = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, email):
        email = email.lower()                     # Ana@X.com y ana@x.com son la misma cuenta
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError('Ya existe una cuenta con ese correo.')
        return email

    def validate(self, datos):
        # Formato y que no se repitan: los revisa el serializer del perfil
        # (así las reglas de CURP, número de control, etc. están en un solo lugar)
        perfil = DatosPerfilSerializer(data={'nombre_completo': datos['nombre_completo'],
                                             'numero_control': datos.get('numero_control', ''),
                                             'curp': datos.get('curp', '')})
        perfil.is_valid(raise_exception=True)     # si falla, el error sale con el nombre del campo
        datos['perfil'] = perfil.validated_data   # datos ya limpios (mayúsculas, None...) para create()
        return datos

    def create(self, datos):
        # El correo se guarda también como nombre de usuario: así se inicia sesión con el correo.
        # create_user cifra la contraseña (nunca se guarda en texto).
        usuario = User.objects.create_user(username=datos['email'], email=datos['email'],
                                           password=datos['contrasena'])
        for campo, valor in datos['perfil'].items():     # el perfil se crea solo al crear el usuario
            setattr(usuario.perfil, campo, valor)        # setattr(obj, 'curp', x) es lo mismo que obj.curp = x
        usuario.perfil.save()                            # Perfil.save() copia el nombre a first_name
        return usuario


class LoginSerializer(serializers.Serializer):
    """Revisa correo y contraseña con authenticate() de Django."""
    correo = serializers.CharField()          # correo (o nombre de usuario del administrador)
    contrasena = serializers.CharField(write_only=True)

    def validate(self, datos):
        # authenticate devuelve el usuario si la contraseña es correcta, o None si no.
        # Se usa el mismo mensaje para "no existe" y "contraseña mal" para no revelar qué correos existen.
        usuario = authenticate(username=datos['correo'].strip(), password=datos['contrasena'])
        if usuario is None:
            raise serializers.ValidationError('Correo o contraseña incorrectos.')   # sale en non_field_errors
        datos['usuario'] = usuario            # la vista login() lo toma de validated_data
        return datos


class PerfilSerializer(serializers.ModelSerializer):
    """Datos del usuario que inició sesión (solo lectura; para editar se usa DatosPerfilSerializer)."""
    # source='...' toma el valor de otro atributo. 'perfil.curp' sigue la relación usuario -> perfil.
    nombre = serializers.CharField(source='first_name', read_only=True)
    # SerializerMethodField: el valor lo calcula el método get_<nombre>() de abajo
    rol = serializers.SerializerMethodField()
    rol_display = serializers.SerializerMethodField()
    es_admin = serializers.SerializerMethodField()
    nombre_completo = serializers.CharField(source='perfil.nombre_completo', read_only=True)
    # default=None: si el valor no existe se manda null en lugar de fallar
    numero_control = serializers.CharField(source='perfil.numero_control', read_only=True, default=None)
    curp = serializers.CharField(source='perfil.curp', read_only=True, default=None)
    cct = serializers.CharField(source='perfil.cct', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'nombre', 'email', 'username', 'rol', 'rol_display', 'es_admin',
                  'nombre_completo', 'numero_control', 'curp', 'cct']
        read_only_fields = fields

    def get_rol(self, obj):
        return rol_de(obj)                           # 'alumno', 'docente', 'tutor' o 'admin'

    def get_rol_display(self, obj):
        return dict(Perfil.ROLES)[rol_de(obj)]       # 'Alumno', 'Docente', 'Tutor' o 'Administrador'

    def get_es_admin(self, obj):
        return es_admin(obj)                         # React lo usa para mostrar el menú de Administración

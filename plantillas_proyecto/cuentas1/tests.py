"""Pruebas de cuentas. Se corren con:  python manage.py test

Cada prueba usa una base de datos temporal vacía; no toca db.sqlite3.

CÓMO FUNCIONAN LAS PRUEBAS
--------------------------
- Cada clase hereda de APITestCase. Cada método que empieza con test_ es una prueba.
- setUp() se ejecuta ANTES de cada prueba: crea los usuarios y datos que necesita.
- Después de cada prueba la base de datos temporal se limpia, así una prueba no afecta a otra.
- self.client es un "navegador falso" que hace peticiones a la API (get, post, patch, delete).
- self.client.force_authenticate(usuario) hace las peticiones como ese usuario (sin token).
- self.client.credentials(HTTP_AUTHORIZATION='Token ...') manda un token real.
- assertEqual(a, b) / assertIn / assertTrue... fallan la prueba si no se cumple la condición.
"""
from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class AutenticacionTests(APITestCase):
    """Registro, login con token, editar perfil y logout."""
    def test_registro_login_perfil_logout(self):
        """Flujo completo: registro -> login (token) -> editar perfil -> logout (el token deja de servir)."""
        r = self.client.post('/api/auth/registro/', {'nombre_completo': 'Ana López', 'email': 'Ana@X.com', 'contrasena': 'Clave12345!'})
        self.assertEqual(r.status_code, 201)
        self.assertTrue(User.objects.filter(username='ana@x.com', first_name='Ana López').exists())

        r = self.client.post('/api/auth/login/', {'correo': 'ana@x.com', 'contrasena': 'Clave12345!'})
        self.assertEqual(r.status_code, 200)
        token = r.data['token']
        self.assertFalse(r.data['usuario']['es_admin'])
        self.assertEqual(r.data['usuario']['rol'], 'alumno')

        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)
        r = self.client.patch('/api/auth/perfil/', {'nombre_completo': 'Ana María', 'email': 'otro@x.com'})
        self.assertEqual(r.data['nombre'], 'Ana María')
        self.assertEqual(r.data['nombre_completo'], 'Ana María')
        self.assertEqual(r.data['email'], 'ana@x.com')           # el correo no se puede cambiar

        self.assertEqual(self.client.post('/api/auth/logout/').status_code, 204)
        self.assertEqual(self.client.get('/api/auth/perfil/').status_code, 401)  # el token ya no sirve

    def test_errores_de_registro_y_login(self):
        """Correo repetido, contraseña corta y contraseña incorrecta responden 400."""
        User.objects.create_user('ana@x.com', 'ana@x.com', 'Clave12345!')
        r = self.client.post('/api/auth/registro/', {'nombre_completo': 'X', 'email': 'ana@x.com', 'contrasena': 'Clave12345!'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('email', r.data)
        r = self.client.post('/api/auth/registro/', {'nombre_completo': 'X', 'email': 'b@x.com', 'contrasena': '123'})
        self.assertIn('contrasena', r.data)
        r = self.client.post('/api/auth/login/', {'correo': 'ana@x.com', 'contrasena': 'mal'})
        self.assertEqual(r.status_code, 400)


class RolesTests(APITestCase):
    """Las cuentas nuevas son de alumno y el superusuario es administrador."""
    def test_registro_crea_alumno_y_superusuario_es_admin(self):
        """El registro crea alumnos; createsuperuser crea administradores."""
        self.client.post('/api/auth/registro/', {'nombre_completo': 'Ana', 'email': 'ana@x.com', 'contrasena': 'Clave12345!'})
        ana = User.objects.get(username='ana@x.com')
        self.assertEqual(ana.perfil.rol, 'alumno')
        admin = User.objects.create_superuser('admin', 'a@x.com', 'Clave12345!')
        self.assertEqual(admin.perfil.rol, 'admin')
        r = self.client.post('/api/auth/login/', {'correo': 'admin', 'contrasena': 'Clave12345!'})
        self.assertEqual((r.data['usuario']['rol'], r.data['usuario']['es_admin']), ('admin', True))

    def test_registro_no_permite_elegir_rol(self):
        """Mandar "rol" al registrarse se ignora: la cuenta queda como alumno."""
        self.client.post('/api/auth/registro/', {'nombre_completo': 'X', 'email': 'x@x.com', 'contrasena': 'Clave12345!', 'rol': 'admin'})
        self.assertEqual(User.objects.get(username='x@x.com').perfil.rol, 'alumno')



class DatosEscolaresTests(APITestCase):
    """Nombre completo, número de control, CURP y C.C.T.: formato y que no se repitan."""
    CURP = 'GODE561231HDFRRN09'

    def registrar(self, **extra):
        """Atajo: registra a Ana; extra agrega o cambia campos del formulario."""
        datos = {'nombre_completo': 'Ana López Pérez', 'email': 'ana@x.com', 'contrasena': 'Clave12345!'}
        datos.update(extra)
        return self.client.post('/api/auth/registro/', datos)

    def test_registro_con_numero_de_control_y_curp(self):
        """Los datos escolares se guardan en mayúsculas."""
        r = self.registrar(numero_control=' 22150001 ', curp=self.CURP.lower())
        self.assertEqual(r.status_code, 201, r.data)
        perfil = User.objects.get(username='ana@x.com').perfil
        self.assertEqual((perfil.numero_control, perfil.curp, perfil.nombre_completo), ('22150001', self.CURP, 'Ana López Pérez'))
        self.assertEqual(perfil.usuario.first_name, 'Ana López Pérez')

    def test_registro_sin_datos_opcionales(self):
        """Número de control y CURP se pueden omitir (quedan en null)."""
        self.assertEqual(self.registrar().status_code, 201)
        self.assertEqual(self.registrar(email='b@x.com').status_code, 201)     # dos perfiles sin CURP no chocan
        self.assertIsNone(User.objects.get(username='b@x.com').perfil.curp)

    def test_formatos_invalidos(self):
        """CURP y número de control con mal formato responden 400 con el campo que falló."""
        r = self.registrar(curp='ABC123', numero_control='22 15')
        self.assertEqual(r.status_code, 400)
        self.assertIn('curp', r.data)
        self.assertIn('numero_control', r.data)

    def test_no_se_repiten(self):
        """Dos cuentas no pueden tener el mismo número de control ni la misma CURP."""
        self.registrar(numero_control='22150001', curp=self.CURP)
        r = self.registrar(email='b@x.com', numero_control='22150001', curp=self.CURP)
        self.assertEqual(r.data['numero_control'], ['Ya hay una cuenta con ese número de control.'])
        self.assertEqual(r.data['curp'], ['Ya hay una cuenta con esa CURP.'])

    def test_editar_en_perfil_y_cct(self):
        """PATCH /api/auth/perfil/ cambia C.C.T. y CURP, valida el formato y permite borrar la CURP."""
        self.registrar()
        usuario = User.objects.get(username='ana@x.com')
        self.client.force_authenticate(usuario)
        r = self.client.patch('/api/auth/perfil/', {'cct': '15ect0001k', 'curp': self.CURP})
        self.assertEqual((r.data['cct'], r.data['curp']), ('15ECT0001K', self.CURP))
        self.assertIn('cct', self.client.patch('/api/auth/perfil/', {'cct': '123'}).data)
        r = self.client.patch('/api/auth/perfil/', {'curp': ''})                  # se puede borrar
        self.assertIsNone(r.data['curp'])
        self.assertIn('nombre_completo', self.client.patch('/api/auth/perfil/', {'nombre_completo': '  '}).data)

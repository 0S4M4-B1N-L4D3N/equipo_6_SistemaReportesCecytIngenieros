"""Pruebas de la API del portal. Se corren con:  python manage.py test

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

from .models import Incidencia, Servicio, Sugerencia, Ubicacion


class PortalApiTests(APITestCase):
    """Reportes, servicios y panel con un alumno y un administrador."""
    def setUp(self):
        # La migración 0002 ya cargó 4 servicios y 4 ubicaciones
        self.ana = User.objects.create_user('ana@x.com', 'ana@x.com', 'Clave12345!', first_name='Ana')
        self.beto = User.objects.create_user('beto@x.com', 'beto@x.com', 'Clave12345!', first_name='Beto')
        self.admin = User.objects.create_superuser('admin', 'admin@x.com', 'Clave12345!')
        self.servicio = Servicio.objects.get(nombre='Biblioteca')
        self.ubicacion = Ubicacion.objects.first()

    def como(self, usuario):
        """Atajo: las siguientes peticiones se hacen como este usuario."""
        self.client.force_authenticate(usuario)

    def test_sin_token_no_hay_acceso(self):
        """Sin token, la API responde 401."""
        for url in ['/api/servicios/', '/api/incidencias/', '/api/resumen/', '/api/estadisticas/']:
            self.assertEqual(self.client.get(url).status_code, 401, url)

    def test_alumno_crea_y_ve_solo_sus_reportes(self):
        """El alumno crea reportes (siempre "pendiente") y no ve los de otros (404)."""
        self.como(self.ana)
        r = self.client.post('/api/incidencias/', {'titulo': 'Silla rota', 'descripcion': 'x',
                                                    'servicio': self.servicio.id, 'ubicacion': self.ubicacion.id,
                                                    'estado': 'resuelto'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['estado'], 'pendiente')          # el alumno no puede elegir el estado
        self.assertEqual(r.data['servicio_nombre'], 'Biblioteca')
        self.como(self.beto)
        self.assertEqual(len(self.client.get('/api/incidencias/').data), 0)
        incidencia = Incidencia.objects.get()
        self.assertEqual(self.client.get(f'/api/incidencias/{incidencia.id}/').status_code, 404)

    def test_reporte_valida_campos(self):
        """Campos obligatorios y servicio inactivo al crear un reporte."""
        self.como(self.ana)
        r = self.client.post('/api/incidencias/', {'titulo': '', 'descripcion': ''})
        self.assertEqual(r.status_code, 400)
        self.assertTrue({'titulo', 'descripcion', 'servicio', 'ubicacion'} <= set(r.data))
        self.servicio.activo = False
        self.servicio.save()
        r = self.client.post('/api/incidencias/', {'titulo': 'a', 'descripcion': 'b',
                                                    'servicio': self.servicio.id, 'ubicacion': self.ubicacion.id})
        self.assertIn('servicio', r.data)

    def test_alumno_no_hace_cosas_de_admin(self):
        """Un alumno recibe 403 en todas las acciones de administrador."""
        incidencia = Incidencia.objects.create(usuario=self.ana, titulo='t', descripcion='d',
                                               servicio=self.servicio, ubicacion=self.ubicacion)
        self.como(self.ana)
        self.assertEqual(self.client.patch(f'/api/incidencias/{incidencia.id}/estado/', {'estado': 'resuelto'}).status_code, 403)
        self.assertEqual(self.client.delete(f'/api/incidencias/{incidencia.id}/').status_code, 403)
        self.assertEqual(self.client.post('/api/servicios/', {'nombre': 'X'}).status_code, 403)
        self.assertEqual(self.client.delete(f'/api/ubicaciones/{self.ubicacion.id}/').status_code, 403)
        self.assertEqual(self.client.get('/api/usuarios/').status_code, 403)
        self.assertEqual(self.client.get('/api/estadisticas/').status_code, 403)

    def test_servicios_activos_y_busqueda(self):
        """El alumno solo ve servicios activos; ?q= busca por nombre; el admin ve todos."""
        Servicio.objects.filter(nombre='Enfermería').update(activo=False)
        self.como(self.ana)
        self.assertEqual(len(self.client.get('/api/servicios/').data), 3)
        self.assertEqual([s['nombre'] for s in self.client.get('/api/servicios/?q=bibl').data], ['Biblioteca'])
        self.como(self.admin)
        self.assertEqual(len(self.client.get('/api/servicios/').data), 4)

    def test_admin_gestiona_todo(self):
        """El admin cambia estados, crea servicios y ubicaciones, ve estadísticas y borra usuarios."""
        incidencia = Incidencia.objects.create(usuario=self.ana, titulo='t', descripcion='d',
                                               servicio=self.servicio, ubicacion=self.ubicacion)
        Sugerencia.objects.create(usuario=self.beto, titulo='Huerto', propuesta='p')
        self.como(self.admin)
        r = self.client.patch(f'/api/incidencias/{incidencia.id}/estado/', {'estado': 'en_proceso'})
        self.assertEqual(r.data['estado_display'], 'En proceso')
        self.assertEqual(self.client.patch(f'/api/incidencias/{incidencia.id}/estado/', {'estado': 'x'}).status_code, 400)
        self.assertEqual(len(self.client.get('/api/sugerencias/').data), 1)
        r = self.client.post('/api/servicios/', {'nombre': 'Cafetería', 'descripcion': 'Comida', 'activo': True})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.client.patch(f"/api/servicios/{r.data['id']}/", {'activo': False}).data['activo'], False)
        self.assertEqual(self.client.post('/api/ubicaciones/', {'nombre': 'Canchas', 'direccion': 'Patio'}).status_code, 201)
        self.assertEqual(self.client.get('/api/estadisticas/').data['usuarios'], 3)
        self.assertEqual(self.client.delete(f'/api/usuarios/{self.admin.id}/').status_code, 400)   # protegido
        self.assertEqual(self.client.delete(f'/api/usuarios/{self.beto.id}/').status_code, 204)
        self.assertFalse(Sugerencia.objects.exists())    # se borran sus sugerencias (CASCADE)

    def test_resumen_del_panel(self):
        """Los contadores de /api/resumen/ cuentan solo lo del usuario."""
        Incidencia.objects.create(usuario=self.ana, titulo='t', descripcion='d', servicio=self.servicio, ubicacion=self.ubicacion)
        self.como(self.ana)
        self.assertEqual(self.client.get('/api/resumen/').data, {'incidencias': 1, 'sugerencias': 0, 'conducta': 0})


class RolesApiTests(APITestCase):
    """El administrador crea cuentas de cada tipo y cambia roles."""
    def setUp(self):
        self.superusuario = User.objects.create_superuser('admin', 'admin@x.com', 'Clave12345!')
        self.alumno = User.objects.create_user('ana@x.com', 'ana@x.com', 'Clave12345!', first_name='Ana')

    def test_admin_crea_cuentas_de_cada_tipo(self):
        """POST /api/usuarios/ crea cuentas de alumno, docente, tutor y admin."""
        self.client.force_authenticate(self.superusuario)
        for rol in ['alumno', 'docente', 'tutor', 'admin']:
            r = self.client.post('/api/usuarios/', {'nombre_completo': rol, 'email': f'{rol}@x.com', 'contrasena': 'Clave12345!', 'rol': rol})
            self.assertEqual(r.status_code, 201, r.data)
            self.assertEqual(r.data['rol'], rol)
        r = self.client.post('/api/usuarios/', {'nombre_completo': 'X', 'email': 'ana@x.com', 'contrasena': 'Clave12345!', 'rol': 'tutor'})
        self.assertIn('email', r.data)
        r = self.client.post('/api/usuarios/', {'nombre_completo': 'X', 'email': 'y@x.com', 'contrasena': 'Clave12345!', 'rol': 'jefe'})
        self.assertIn('rol', r.data)
        r = self.client.post('/api/usuarios/', {'nombre_completo': 'Profe Juan', 'email': 'juan@x.com', 'contrasena': 'Clave12345!',
                                                 'rol': 'docente', 'cct': '15ect0001k'})
        self.assertEqual((r.data['nombre'], r.data['cct']), ('Profe Juan', '15ECT0001K'))
        self.assertIn('cct', self.client.post('/api/usuarios/', {'nombre_completo': 'X', 'email': 'z@x.com',
                                                               'contrasena': 'Clave12345!', 'rol': 'docente', 'cct': 'mal'}).data)
        self.assertEqual(self.client.get('/api/estadisticas/').data['por_rol'],
                         {'alumno': 2, 'docente': 2, 'tutor': 1, 'admin': 2})

    def test_admin_por_rol_tiene_permisos_de_admin(self):
        """Una cuenta con rol admin (sin ser superusuario) entra a todo lo de admin."""
        self.client.force_authenticate(self.superusuario)
        self.client.patch(f'/api/usuarios/{self.alumno.id}/rol/', {'rol': 'admin'})
        self.client.force_authenticate(self.alumno)
        self.assertEqual(self.client.get('/api/estadisticas/').status_code, 200)
        self.assertEqual(self.client.get('/api/auth/perfil/').data['es_admin'], True)

    def test_docente_y_tutor_no_son_admin(self):
        """Docente y tutor reciben 403 en las rutas de administrador."""
        for rol in ['docente', 'tutor']:
            self.alumno.perfil.rol = rol
            self.alumno.perfil.save()
            self.client.force_authenticate(self.alumno)
            self.assertEqual(self.client.get('/api/usuarios/').status_code, 403)
            self.assertEqual(self.client.get('/api/servicios/').status_code, 200)

    def test_reglas_al_cambiar_rol_y_borrar(self):
        """No se cambia el rol propio ni el de un superusuario, ni se borran administradores."""
        self.client.force_authenticate(self.superusuario)
        r = self.client.patch(f'/api/usuarios/{self.alumno.id}/rol/', {'rol': 'tutor'})
        self.assertEqual((r.data['rol'], r.data['rol_display']), ('tutor', 'Tutor'))
        self.assertEqual(self.client.patch(f'/api/usuarios/{self.superusuario.id}/rol/', {'rol': 'alumno'}).status_code, 400)
        self.assertEqual(self.client.patch(f'/api/usuarios/{self.alumno.id}/rol/', {'rol': 'x'}).status_code, 400)
        # un administrador por rol no se puede borrar
        self.client.patch(f'/api/usuarios/{self.alumno.id}/rol/', {'rol': 'admin'})
        self.assertEqual(self.client.delete(f'/api/usuarios/{self.alumno.id}/').status_code, 400)
        # ni cambiarse su propio rol
        self.client.force_authenticate(self.alumno)
        self.assertEqual(self.client.patch(f'/api/usuarios/{self.alumno.id}/rol/', {'rol': 'alumno'}).status_code, 400)


class TutorTests(APITestCase):
    """El tutor ve todo pero no puede crear, editar ni borrar."""
    """El tutor ve todo, pero no puede crear, editar ni borrar nada."""

    def setUp(self):
        self.alumno = User.objects.create_user('ana@x.com', 'ana@x.com', 'Clave12345!', first_name='Ana')
        self.tutor = User.objects.create_user('tutor@x.com', 'tutor@x.com', 'Clave12345!', first_name='Tutor')
        self.tutor.perfil.rol = 'tutor'
        self.tutor.perfil.save()
        servicio, ubicacion = Servicio.objects.first(), Ubicacion.objects.first()
        self.incidencia = Incidencia.objects.create(usuario=self.alumno, titulo='t', descripcion='d',
                                                    servicio=servicio, ubicacion=ubicacion)
        self.sugerencia = Sugerencia.objects.create(usuario=self.alumno, titulo='s', propuesta='p')
        self.client.force_authenticate(self.tutor)

    def test_tutor_ve_todo(self):
        """El tutor ve los reportes y sugerencias de todos, y los totales en el panel."""
        self.assertEqual(len(self.client.get('/api/incidencias/').data), 1)
        self.assertEqual(self.client.get(f'/api/incidencias/{self.incidencia.id}/').data['usuario_nombre'], 'Ana')
        self.assertEqual(len(self.client.get('/api/sugerencias/').data), 1)
        self.assertEqual(self.client.get('/api/resumen/').data, {'incidencias': 1, 'sugerencias': 1, 'conducta': 0})
        self.assertEqual(self.client.get('/api/servicios/').status_code, 200)
        self.assertEqual(self.client.get('/api/ubicaciones/').status_code, 200)

    def test_tutor_no_modifica_nada(self):
        """El tutor recibe 403 al crear, editar o borrar cualquier cosa."""
        servicio, ubicacion = Servicio.objects.first(), Ubicacion.objects.first()
        r = self.client.post('/api/incidencias/', {'titulo': 'x', 'descripcion': 'y', 'servicio': servicio.id, 'ubicacion': ubicacion.id})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.data['detail'], 'Las cuentas de tutor son de solo lectura.')
        self.assertEqual(self.client.post('/api/sugerencias/', {'titulo': 'x', 'propuesta': 'y'}).status_code, 403)
        self.assertEqual(self.client.patch(f'/api/incidencias/{self.incidencia.id}/estado/', {'estado': 'resuelto'}).status_code, 403)
        self.assertEqual(self.client.delete(f'/api/incidencias/{self.incidencia.id}/').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/sugerencias/{self.sugerencia.id}/').status_code, 403)
        self.assertEqual(self.client.post('/api/servicios/', {'nombre': 'x'}).status_code, 403)
        self.assertEqual(self.client.patch('/api/auth/perfil/', {'nombre': 'Otro'}).status_code, 403)
        self.assertEqual(self.client.get('/api/usuarios/').status_code, 403)
        self.assertEqual(Incidencia.objects.count(), 1)

    def test_alumno_sigue_viendo_solo_lo_suyo(self):
        """Que exista un tutor no cambia lo que ve un alumno."""
        otro = User.objects.create_user('b@x.com', 'b@x.com', 'Clave12345!')
        self.client.force_authenticate(otro)
        self.assertEqual(len(self.client.get('/api/incidencias/').data), 0)
        self.assertEqual(len(self.client.get('/api/sugerencias/').data), 0)


class ReporteConductaTests(APITestCase):
    """Reportes de conducta: quién los hace, quién los ve y validaciones."""
    """Los docentes hacen reportes de comportamiento de los alumnos."""

    def setUp(self):
        def cuenta(correo, rol):
            u = User.objects.create_user(correo, correo, 'Clave12345!', first_name=correo.split('@')[0].title())
            u.perfil.rol = rol
            u.perfil.save()
            return u
        self.ana = cuenta('ana@x.com', 'alumno')
        self.beto = cuenta('beto@x.com', 'alumno')
        self.profe = cuenta('profe@x.com', 'docente')
        self.profe2 = cuenta('profe2@x.com', 'docente')
        self.tutor = cuenta('tutor@x.com', 'tutor')
        self.admin = User.objects.create_superuser('admin', 'admin@x.com', 'Clave12345!')

    def reportar(self, docente, alumno, **extra):
        """Atajo: el docente hace un reporte de conducta al alumno (extra cambia cualquier campo)."""
        self.client.force_authenticate(docente)
        datos = {'alumno': alumno.id, 'asunto': 'Uso de celular', 'descripcion': 'Usó el celular en clase.', 'gravedad': 'leve'}
        datos.update(extra)
        return self.client.post('/api/conducta/', datos)

    def test_docente_reporta_y_cada_quien_ve_lo_suyo(self):
        """El docente ve los reportes que hizo; el alumno, los que recibió."""
        r = self.reportar(self.profe, self.ana, gravedad='moderada')
        self.assertEqual(r.status_code, 201)
        self.assertEqual((r.data['docente_nombre'], r.data['alumno_nombre'], r.data['gravedad_display']), ('Profe', 'Ana', 'Moderada'))
        self.reportar(self.profe2, self.beto)
        # el docente ve solo los que hizo
        self.client.force_authenticate(self.profe)
        self.assertEqual([x['alumno_nombre'] for x in self.client.get('/api/conducta/').data], ['Ana'])
        self.assertEqual(self.client.get('/api/resumen/').data['conducta'], 1)
        # el alumno ve solo los que le hicieron
        self.client.force_authenticate(self.ana)
        self.assertEqual(len(self.client.get('/api/conducta/').data), 1)
        self.assertEqual(self.client.get('/api/resumen/').data['conducta'], 1)
        self.client.force_authenticate(self.beto)
        self.assertEqual(self.client.get('/api/conducta/').data[0]['docente_nombre'], 'Profe2')
        # tutor y admin ven todos
        for quien in (self.tutor, self.admin):
            self.client.force_authenticate(quien)
            self.assertEqual(len(self.client.get('/api/conducta/').data), 2)
        self.assertEqual(self.client.get('/api/estadisticas/').data['conducta'], 2)

    def test_quien_no_puede_reportar(self):
        """Alumno y tutor reciben 403 al intentar hacer un reporte de conducta."""
        for quien in (self.ana, self.tutor):
            r = self.reportar(quien, self.beto)
            self.assertEqual(r.status_code, 403)
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.get('/api/alumnos/').status_code, 403)

    def test_validaciones(self):
        """Solo se reporta a alumnos, la gravedad debe ser válida y los campos son obligatorios."""
        self.assertIn('alumno', self.reportar(self.profe, self.profe2).data)        # solo a alumnos
        self.assertIn('gravedad', self.reportar(self.profe, self.ana, gravedad='x').data)
        self.client.force_authenticate(self.profe)
        r = self.client.post('/api/conducta/', {})
        self.assertTrue({'alumno', 'asunto', 'descripcion'} <= set(r.data))
        self.assertEqual([a['nombre'] for a in self.client.get('/api/alumnos/').data], ['Ana', 'Beto'])

    def test_borrar(self):
        """Un docente solo borra sus reportes (otro docente ni los ve) y el alumno no puede borrar."""
        reporte = self.reportar(self.profe, self.ana).data['id']
        self.client.force_authenticate(self.profe2)                                   # otro docente: no lo ve
        self.assertEqual(self.client.delete(f'/api/conducta/{reporte}/').status_code, 404)
        self.client.force_authenticate(self.ana)                                     # el alumno no borra
        self.assertEqual(self.client.delete(f'/api/conducta/{reporte}/').status_code, 403)
        self.client.force_authenticate(self.profe)                                    # el autor sí
        self.assertEqual(self.client.delete(f'/api/conducta/{reporte}/').status_code, 204)

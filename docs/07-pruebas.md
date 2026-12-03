# 7. Pruebas

El backend tiene **27 pruebas automáticas** que llaman a la API igual que lo haría React. Cada prueba usa una base de datos temporal vacía, así que **no toca `db.sqlite3`**.

## Cómo correrlas

```bash
cd plantillas_proyecto
source .venv/bin/activate
python manage.py test                    # todas
python manage.py test cuentas1           # solo una app
python manage.py test portal.tests.TutorTests   # solo un grupo
```

Si todo está bien, el final dice `OK`. Si algo falla, dice qué prueba falló y en qué línea.

Córrelas **antes de subir cambios** a GitHub.

## Qué se prueba

### `cuentas1/tests.py`

| Grupo | Prueba | Qué comprueba |
| --- | --- | --- |
| AutenticacionTests | `test_registro_login_perfil_logout` | Flujo completo: registrarse, iniciar sesión, editar el perfil (sin poder cambiar el correo) y cerrar sesión (el token deja de servir) |
| | `test_errores_de_registro_y_login` | Correo repetido, contraseña corta y credenciales incorrectas |
| RolesTests | `test_registro_crea_alumno_y_superusuario_es_admin` | Las cuentas nuevas son de alumno y el superusuario es admin |
| | `test_registro_no_permite_elegir_rol` | Mandar `rol` al registrarse no sirve de nada |
| DatosEscolaresTests | `test_registro_con_numero_de_control_y_curp` | Se guardan en mayúsculas |
| | `test_registro_sin_datos_opcionales` | Número de control y CURP son opcionales |
| | `test_formatos_invalidos` | CURP y número de control con formato incorrecto |
| | `test_no_se_repiten` | No puede haber dos cuentas con el mismo número de control o CURP |
| | `test_editar_en_perfil_y_cct` | Editar los datos escolares desde el perfil y validar la C.C.T. |

### `portal/tests.py`

| Grupo | Prueba | Qué comprueba |
| --- | --- | --- |
| PortalApiTests | `test_sin_token_no_hay_acceso` | Sin sesión la API responde 401 |
| | `test_alumno_crea_y_ve_solo_sus_reportes` | Un alumno no ve los reportes de otros |
| | `test_reporte_valida_campos` | Campos obligatorios y servicio inactivo |
| | `test_alumno_no_hace_cosas_de_admin` | El alumno no puede cambiar estados, borrar ni ver estadísticas |
| | `test_servicios_activos_y_busqueda` | Servicios inactivos ocultos y búsqueda con `?q=` |
| | `test_admin_gestiona_todo` | El admin administra servicios, ubicaciones, estados y usuarios |
| | `test_resumen_del_panel` | Contadores del panel |
| RolesApiTests | `test_admin_crea_cuentas_de_cada_tipo` | Crear cuentas de alumno, docente, tutor y admin |
| | `test_admin_por_rol_tiene_permisos_de_admin` | Una cuenta con rol admin (sin ser superusuario) entra a todo |
| | `test_docente_y_tutor_no_son_admin` | Docente y tutor no entran a la administración |
| | `test_reglas_al_cambiar_rol_y_borrar` | No cambiar tu propio rol, ni el de un superusuario, ni borrar administradores |
| TutorTests | `test_tutor_ve_todo` | El tutor ve los reportes y sugerencias de todos |
| | `test_tutor_no_modifica_nada` | El tutor recibe 403 al crear, editar o borrar |
| | `test_alumno_sigue_viendo_solo_lo_suyo` | El rol de tutor no cambia lo que ve un alumno |
| ReporteConductaTests | `test_docente_reporta_y_cada_quien_ve_lo_suyo` | El docente ve los que hizo y el alumno los que recibió |
| | `test_quien_no_puede_reportar` | Alumno y tutor no pueden hacer reportes de conducta |
| | `test_validaciones` | Solo se reporta a alumnos y la gravedad tiene que ser válida |
| | `test_borrar` | Un docente solo borra sus reportes (otro docente ni los ve) y el alumno no puede borrar |

## Prueba manual rápida

Después de un cambio grande, revisa a mano con una cuenta de cada tipo:

1. **Alumno**: registrarse, reportar un problema, enviar una sugerencia, ver "Conducta" (solo lectura).
2. **Docente**: hacer un reporte de conducta a un alumno y borrarlo.
3. **Tutor**: comprobar que ve todo y que no aparece ningún formulario.
4. **Admin**: cambiar el estado de un reporte, crear una cuenta y cambiarle el rol.
5. Abrir el sitio en el celular, o achicar la ventana, para revisar que el menú funcione.

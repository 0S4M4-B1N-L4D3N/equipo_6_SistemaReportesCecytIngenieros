# 3. Roles y permisos

Cada usuario tiene un **tipo de cuenta** (rol), guardado en `Perfil.rol` (`cuentas1/models.py`).

| Rol | Valor interno | Cómo se obtiene |
| --- | --- | --- |
| Alumno | `alumno` | Al registrarse en el sitio. Todas las cuentas nuevas son de alumno |
| Docente | `docente` | El administrador crea la cuenta o le cambia el tipo |
| Tutor | `tutor` | El administrador crea la cuenta o le cambia el tipo |
| Administrador | `admin` | `python manage.py createsuperuser`, o el administrador la crea desde el sitio |

Un **superusuario** de Django siempre cuenta como administrador, aunque su perfil diga otra cosa (`rol_de()` lo revisa primero).

## Qué puede hacer cada rol

✅ = puede · 👁 = solo ver · — = no puede

| Acción | Alumno | Docente | Tutor | Admin |
| --- | :---: | :---: | :---: | :---: |
| Registrarse en el sitio | ✅ (queda como alumno) | — | — | — |
| Ver y editar **su perfil** | ✅ | ✅ | 👁 | ✅ |
| Ver servicios y ubicaciones | ✅ (servicios activos) | ✅ (activos) | 👁 (activos) | ✅ (todos) |
| Crear, editar o borrar servicios y ubicaciones | — | — | — | ✅ |
| **Reportar un problema** (incidencia) | ✅ | ✅ | — | ✅ |
| Ver reportes de problemas | Los suyos | Los suyos | 👁 Todos | Todos |
| Cambiar el estado de un reporte | — | — | — | ✅ |
| Borrar un reporte de problema | — | — | — | ✅ |
| **Enviar una sugerencia** | ✅ | ✅ | — | ✅ |
| Ver sugerencias | Las suyas | Las suyas | 👁 Todas | Todas |
| Borrar sugerencias | — | — | — | ✅ |
| **Hacer un reporte de conducta** | — | ✅ | — | ✅ |
| Ver reportes de conducta | Los que **recibió** | Los que **hizo** | 👁 Todos | Todos |
| Borrar un reporte de conducta | — | Los que hizo | — | ✅ |
| Ver la lista de alumnos (para reportar) | — | ✅ | — | ✅ |
| Panel de administración (`/administracion`) | — | — | — | ✅ |
| Crear cuentas de cualquier tipo | — | — | — | ✅ |
| Cambiar el tipo de cuenta de otro usuario | — | — | — | ✅ (no el suyo ni el de un superusuario) |
| Borrar cuentas | — | — | — | ✅ (no se borran administradores) |

## Dónde se aplica cada regla

### En Django (la que cuenta)

| Pieza | Archivo | Qué decide |
| --- | --- | --- |
| `rol_de`, `es_admin`, `es_tutor`, `es_docente` | `cuentas1/models.py` | El rol del usuario |
| `get_queryset()` de cada ViewSet | `portal/api.py` | **Qué registros** puede ver (los suyos o todos) |
| `get_permissions()` de cada ViewSet | `portal/api.py` | **Qué acciones** puede hacer |
| `EsAdmin` | `portal/permissions.py` | Solo administradores |
| `LecturaOAdmin` | `portal/permissions.py` | Todos leen; solo el admin modifica (servicios, ubicaciones) |
| `NoEsTutor` | `portal/permissions.py` | El tutor solo puede hacer GET |
| `DocenteOAdmin` | `portal/permissions.py` | Docentes y admin (reportes de conducta, lista de alumnos) |
| Vista `perfil` | `cuentas1/api.py` | El tutor no puede hacer PATCH a su perfil |

Además, hay datos que **pone el servidor** y no se pueden mandar desde el formulario:

- El autor de un reporte o una sugerencia es siempre quien hace la petición.
- El docente de un reporte de conducta es siempre quien lo crea.
- Todo reporte de problema nuevo empieza como `pendiente`.
- Al registrarse no se puede elegir el rol. Si se manda `rol`, se ignora.

Si un usuario intenta algo que su rol no permite, la API responde **403** con un mensaje. Por ejemplo, `{"detail": "Las cuentas de tutor son de solo lectura."}`.

### En React (comodidad)

- `RutaPrivada` y `RutaAdmin` (`componentes/RutasProtegidas.jsx`) mandan al login o al panel si no tienes acceso a una página.
- Cada página revisa `usuario.rol` y `usuario.es_admin` para mostrar u ocultar formularios y botones. Por ejemplo, el tutor no ve el formulario de reportes.
- Al abrir el sitio se vuelve a pedir `/api/auth/perfil/`. Así, si el administrador te cambió el rol, el sitio se actualiza.

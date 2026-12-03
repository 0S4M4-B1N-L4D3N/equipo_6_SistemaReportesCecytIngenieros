# 5. API

Base: `http://localhost:8000/api`. Todas las peticiones y respuestas son JSON.

> Los ejemplos de este documento son respuestas reales de la API, obtenidas con datos de prueba.

## Autenticación

1. `POST /api/auth/login/` con correo y contraseña devuelve un `token`.
2. Ese token se manda en todas las demás peticiones:

```http
Authorization: Token 1b8f8b02f67769455fcfa53e5b9e7d85131f8156
```

Sin token, la API responde:

```json
// 401 Unauthorized
{ "detail": "Las credenciales de autenticación no se proveyeron." }
```

Las únicas rutas que **no** piden token son `registro` y `login`.

## Códigos de respuesta

| Código | Significado |
| --- | --- |
| 200 | Correcto |
| 201 | Creado |
| 204 | Correcto, sin contenido (al borrar o cerrar sesión) |
| 400 | Datos inválidos. El cuerpo dice qué campo falló: `{"campo": ["mensaje"]}` o `{"detail": "..."}` |
| 401 | Falta el token o ya no sirve |
| 403 | Tu tipo de cuenta no puede hacer eso: `{"detail": "..."}` |
| 404 | No existe, o no te pertenece. Por ejemplo, el reporte de otro alumno |

Formato de los errores de validación (400):

```json
{
  "nombre_completo": ["Este campo no puede estar en blanco."],
  "email": ["Ya existe una cuenta con ese correo."],
  "contrasena": ["Asegúrese de que este campo tenga al menos 8 caracteres."]
}
```

Los errores que no son de un campo vienen en `non_field_errors` o en `detail`.

## Resumen de rutas

| Método | Ruta | Quién | Descripción |
| --- | --- | --- | --- |
| POST | `/auth/registro/` | Cualquiera | Crear cuenta de alumno |
| POST | `/auth/login/` | Cualquiera | Iniciar sesión (devuelve el token) |
| POST | `/auth/logout/` | Con sesión | Cerrar sesión (borra el token) |
| GET | `/auth/perfil/` | Con sesión | Datos del usuario actual |
| PATCH | `/auth/perfil/` | Con sesión, menos tutor | Editar datos escolares |
| GET | `/resumen/` | Con sesión | Contadores del panel |
| GET | `/servicios/` | Con sesión | Lista de servicios (`?q=` para buscar) |
| POST, PUT, PATCH, DELETE | `/servicios/`, `/servicios/<id>/` | Admin | Administrar servicios |
| GET | `/ubicaciones/` | Con sesión | Lista de ubicaciones |
| POST, PUT, PATCH, DELETE | `/ubicaciones/`, `/ubicaciones/<id>/` | Admin | Administrar ubicaciones |
| GET | `/incidencias/`, `/incidencias/<id>/` | Con sesión | Reportes de problemas (los propios, o todos si eres tutor/admin) |
| POST | `/incidencias/` | Con sesión, menos tutor | Reportar un problema |
| PATCH | `/incidencias/<id>/estado/` | Admin | Cambiar el estado |
| DELETE | `/incidencias/<id>/` | Admin | Borrar un reporte |
| GET | `/sugerencias/` | Con sesión | Sugerencias (las propias, o todas si eres tutor/admin) |
| POST | `/sugerencias/` | Con sesión, menos tutor | Enviar una sugerencia |
| DELETE | `/sugerencias/<id>/` | Admin | Borrar una sugerencia |
| GET | `/conducta/`, `/conducta/<id>/` | Con sesión | Reportes de conducta (según el rol) |
| POST | `/conducta/` | Docente, admin | Hacer un reporte de conducta |
| DELETE | `/conducta/<id>/` | Docente (los suyos), admin | Borrar un reporte de conducta |
| GET | `/alumnos/` | Docente, admin | Alumnos que se pueden reportar |
| GET | `/usuarios/` | Admin | Lista de usuarios |
| POST | `/usuarios/` | Admin | Crear una cuenta de cualquier tipo |
| PATCH | `/usuarios/<id>/rol/` | Admin | Cambiar el tipo de cuenta |
| DELETE | `/usuarios/<id>/` | Admin | Borrar una cuenta (no administradores) |
| GET | `/estadisticas/` | Admin | Totales del sistema |

---

## Cuentas (`/api/auth/`)

Código: `cuentas1/api.py`, `cuentas1/serializers.py`.

### POST `/auth/registro/`

Crea una cuenta. Siempre queda como **alumno**; si se manda `rol`, se ignora.

| Campo | Obligatorio | Reglas |
| --- | --- | --- |
| `nombre_completo` | Sí | Hasta 200 caracteres |
| `email` | Sí | Correo válido y que no exista. Se guarda en minúsculas |
| `contrasena` | Sí | Mínimo 8 caracteres |
| `numero_control` | No | Letras, números o guiones (4–20). No se repite |
| `curp` | No | Formato oficial de 18 caracteres. No se repite |

```json
// Petición
{
  "nombre_completo": "Ana López Pérez",
  "email": "ana@cecyt.mx",
  "contrasena": "Clave12345!",
  "numero_control": "21150001",
  "curp": "LOPA050312MMCPRN08"
}
// 201
{ "detail": "Cuenta creada. Ya puedes iniciar sesión." }
```

### POST `/auth/login/`

`correo` puede ser el correo o el nombre de usuario (útil para el superusuario creado con `createsuperuser`).

```json
// Petición
{ "correo": "ana@cecyt.mx", "contrasena": "Clave12345!" }
// 200
{
  "token": "1b8f8b02f67769455fcfa53e5b9e7d85131f8156",
  "usuario": {
    "id": 2,
    "nombre": "Ana López Pérez",
    "email": "ana@cecyt.mx",
    "username": "ana@cecyt.mx",
    "rol": "alumno",
    "rol_display": "Alumno",
    "es_admin": false,
    "nombre_completo": "Ana López Pérez",
    "numero_control": "21150001",
    "curp": "LOPA050312MMCPRN08",
    "cct": ""
  }
}
// 400
{ "non_field_errors": ["Correo o contraseña incorrectos."] }
```

### POST `/auth/logout/`

Borra el token, que deja de servir. Responde `204` sin cuerpo.

### GET y PATCH `/auth/perfil/`

`GET` devuelve el mismo objeto `usuario` que el login.

`PATCH` acepta cualquiera de estos campos: `nombre_completo`, `numero_control`, `curp`, `cct`. Se pueden mandar en minúsculas, porque se guardan en mayúsculas. El correo y el rol **no** se cambian aquí.

```json
// Petición
{ "cct": "15ect0001k" }
// 200 → objeto usuario con "cct": "15ECT0001K"
```

Un tutor recibe `403 {"detail": "Las cuentas de tutor son de solo lectura."}`.

---

## Panel

### GET `/resumen/`

```json
{ "incidencias": 1, "sugerencias": 1, "conducta": 0 }
```

| Rol | `incidencias` / `sugerencias` | `conducta` |
| --- | --- | --- |
| Alumno | Las suyas | Reportes que **recibió** |
| Docente | Las suyas | Reportes que **hizo** |
| Tutor | Totales de todos | Total de reportes |
| Admin | Las suyas | Total de reportes |

---

## Servicios y ubicaciones

Código: `ServicioViewSet` y `UbicacionViewSet` en `portal/api.py`. Permiso `LecturaOAdmin`: todos leen y solo el admin crea, edita o borra.

### GET `/servicios/?q=bib`

Los usuarios que no son admin solo reciben los servicios **activos**. `q` busca por nombre, sin importar mayúsculas.

```json
[
  {
    "id": 1,
    "nombre": "Biblioteca",
    "descripcion": "Préstamo de libros, sala de lectura y cubículos de estudio en equipo.",
    "activo": true
  }
]
```

Para crear o editar (solo admin) se manda `nombre`, `descripcion` y `activo`.

### GET `/ubicaciones/`

```json
[
  {
    "id": 1,
    "nombre": "Biblioteca",
    "direccion": "Edificio A, planta baja",
    "descripcion": "Sala de lectura, préstamo de libros y cubículos de estudio en equipo."
  }
]
```

Para crear o editar (solo admin) se manda `nombre`, `direccion` y `descripcion`.

---

## Reportes de problemas (`/incidencias/`)

Código: `IncidenciaViewSet`.

### POST `/incidencias/`

| Campo | Obligatorio | Reglas |
| --- | --- | --- |
| `titulo` | Sí | Hasta 150 caracteres |
| `descripcion` | Sí | |
| `servicio` | Sí | id de un servicio **activo** |
| `ubicacion` | Sí | id de una ubicación |

`usuario`, `estado` y `fecha` los pone el servidor.

```json
// Petición
{ "titulo": "No hay internet", "descripcion": "Las computadoras no conectan.", "servicio": 2, "ubicacion": 2 }
// 201
{
  "id": 1,
  "titulo": "No hay internet",
  "descripcion": "Las computadoras no conectan.",
  "servicio": 2,
  "servicio_nombre": "Laboratorio de cómputo",
  "ubicacion": 2,
  "ubicacion_nombre": "Laboratorio de cómputo",
  "estado": "pendiente",
  "estado_display": "Pendiente",
  "fecha": "2026-12-02T20:48:24.766979-06:00",
  "usuario_nombre": "Ana López Pérez"
}
```

### PATCH `/incidencias/<id>/estado/` (admin)

```json
// Petición
{ "estado": "en_proceso" }    // pendiente | en_proceso | resuelto
// 200 → el reporte con "estado": "en_proceso", "estado_display": "En proceso"
```

---

## Sugerencias (`/sugerencias/`)

```json
// POST — petición
{ "titulo": "Más enchufes", "propuesta": "Poner contactos en la biblioteca." }
// 201
{
  "id": 1,
  "titulo": "Más enchufes",
  "propuesta": "Poner contactos en la biblioteca.",
  "fecha": "2026-12-02T20:48:24.772572-06:00",
  "usuario_nombre": "Ana López Pérez"
}
```

---

## Reportes de conducta (`/conducta/`)

Código: `ReporteConductaViewSet`.

Qué devuelve `GET /conducta/`:

| Rol | Reportes |
| --- | --- |
| Alumno | Los que le hicieron |
| Docente | Los que él hizo |
| Tutor y admin | Todos |

### GET `/alumnos/` (docente y admin)

```json
[ { "id": 2, "nombre": "Ana López Pérez", "email": "ana@cecyt.mx", "numero_control": "21150001" } ]
```

### POST `/conducta/` (docente y admin)

| Campo | Obligatorio | Reglas |
| --- | --- | --- |
| `alumno` | Sí | id de una cuenta con rol **alumno** |
| `asunto` | Sí | Hasta 150 caracteres |
| `descripcion` | Sí | |
| `gravedad` | No | `leve` (por defecto), `moderada` o `grave` |

```json
// Petición
{ "alumno": 2, "asunto": "Uso de celular en clase", "descripcion": "Usó el celular durante el examen.", "gravedad": "moderada" }
// 201
{
  "id": 1,
  "alumno": 2,
  "alumno_nombre": "Ana López Pérez",
  "docente_nombre": "Luis Martínez",
  "asunto": "Uso de celular en clase",
  "descripcion": "Usó el celular durante el examen.",
  "gravedad": "moderada",
  "gravedad_display": "Moderada",
  "fecha": "2026-12-02T20:48:25.520844-06:00"
}
// 400
{
  "alumno": ["Solo se pueden hacer reportes de cuentas de alumno."],
  "gravedad": ["\"muy\" no es una elección válida."]
}
// 403 (alumno o tutor)
{ "detail": "Solo los docentes pueden hacer reportes de conducta." }
```

---

## Administración (solo admin)

### GET `/usuarios/`

Lista de objetos como este:

```json
{
  "id": 3,
  "nombre": "Luis Martínez",
  "email": "luis@cecyt.mx",
  "username": "luis@cecyt.mx",
  "rol": "docente",
  "rol_display": "Docente",
  "es_superusuario": false,
  "date_joined": "2026-12-02T20:48:24.785612-06:00",
  "numero_control": null,
  "curp": null,
  "cct": ""
}
```

### POST `/usuarios/`

Lleva los mismos campos que el registro, más `rol` (obligatorio) y `cct` (opcional).

```json
{ "nombre_completo": "Luis Martínez", "email": "luis@cecyt.mx", "contrasena": "Docente123!", "rol": "docente" }
```

### PATCH `/usuarios/<id>/rol/`

```json
{ "rol": "tutor" }     // alumno | docente | tutor | admin
```

Se rechaza (400) si intentas cambiar tu propia cuenta o la de un superusuario.

### DELETE `/usuarios/<id>/`

Responde `204`. Si la cuenta es de un administrador responde `400 {"detail": "Los administradores no se pueden eliminar."}`.

### GET `/estadisticas/`

```json
{
  "usuarios": 4,
  "por_rol": { "alumno": 1, "docente": 1, "tutor": 1, "admin": 1 },
  "servicios": 4,
  "incidencias": 1,
  "ubicaciones": 4,
  "sugerencias": 1,
  "conducta": 0
}
```

---

## Probar la API sin React

Con `curl`:

```bash
# Iniciar sesión
curl -X POST http://localhost:8000/api/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"correo": "ana@cecyt.mx", "contrasena": "Clave12345!"}'

# Usar el token
curl http://localhost:8000/api/incidencias/ -H "Authorization: Token <token>"
```

También puedes abrir cualquier ruta en el navegador (por ejemplo http://localhost:8000/api/servicios/) para ver la página de DRF. Esa página no manda el token, así que responde 401 en las rutas que piden sesión.

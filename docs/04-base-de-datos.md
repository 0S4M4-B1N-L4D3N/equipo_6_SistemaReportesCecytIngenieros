# 4. Base de datos

La base de datos es **SQLite** (`plantillas_proyecto/db.sqlite3`). Las tablas se definen en los `models.py` de cada app. Se crean y actualizan con `python manage.py migrate`.

## Diagrama

```mermaid
erDiagram
    USER ||--|| PERFIL : "tiene"
    USER ||--o{ INCIDENCIA : "reporta"
    USER ||--o{ SUGERENCIA : "propone"
    USER ||--o{ REPORTE_CONDUCTA : "hace (docente)"
    USER ||--o{ REPORTE_CONDUCTA : "recibe (alumno)"
    SERVICIO |o--o{ INCIDENCIA : "sobre"
    UBICACION |o--o{ INCIDENCIA : "en"

    USER {
        int id PK
        string username "= correo"
        string email
        string first_name "= nombre completo"
        string password "cifrada"
        bool is_superuser
    }
    PERFIL {
        int id PK
        int usuario_id FK
        string rol "alumno|docente|tutor|admin"
        string nombre_completo
        string numero_control "único, opcional"
        string curp "única, opcional"
        string cct
    }
    SERVICIO {
        int id PK
        string nombre
        text descripcion
        bool activo
    }
    UBICACION {
        int id PK
        string nombre
        string direccion
        text descripcion
    }
    INCIDENCIA {
        int id PK
        int usuario_id FK
        string titulo
        int servicio_id FK
        text descripcion
        int ubicacion_id FK
        string estado "pendiente|en_proceso|resuelto"
        datetime fecha
    }
    SUGERENCIA {
        int id PK
        int usuario_id FK
        string titulo
        text propuesta
        datetime fecha
    }
    REPORTE_CONDUCTA {
        int id PK
        int docente_id FK
        int alumno_id FK
        string asunto
        text descripcion
        string gravedad "leve|moderada|grave"
        datetime fecha
    }
```

## Modelos de `cuentas1`

### User (de Django)

Es el modelo de usuarios que ya trae Django (`django.contrib.auth`). El sistema lo usa así:

- `username` y `email` guardan el **correo**, en minúsculas. Por eso se inicia sesión con el correo.
- `first_name` guarda el nombre completo. `Perfil.save()` lo copia solo.
- `password` se guarda cifrada. Nunca se guarda ni se devuelve en texto.
- `is_superuser` vale `True` para las cuentas hechas con `createsuperuser`.

### Perfil

Guarda los datos extra de cada usuario. La relación es 1 a 1 con User (`usuario.perfil`). Se crea **automáticamente** al crear un usuario, con la señal `post_save`: el superusuario queda como `admin` y todos los demás como `alumno`.

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `usuario` | OneToOne → User | Si se borra el usuario, se borra el perfil |
| `rol` | texto (10) | `alumno` (por defecto), `docente`, `tutor` o `admin` |
| `nombre_completo` | texto (200) | Obligatorio al registrarse; se copia a `User.first_name` |
| `numero_control` | texto (20) | Opcional. **No se repite**. Solo letras, números o guiones, de 4 a 20 caracteres |
| `curp` | texto (18) | Opcional. **No se repite**. Formato oficial: `^[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d$` |
| `cct` | texto (10) | Opcional. Clave de Centro de Trabajo: `^\d{2}[A-Z]{3}\d{4}[A-Z]$` (ej. `15ECT0001K`) |

Al guardar, `numero_control`, `curp` y `cct` se convierten a mayúsculas y se les quitan los espacios. Un valor vacío se guarda como `NULL`, para que varias cuentas puedan quedarse sin número de control o sin CURP sin chocar con la regla de "no se repite".

## Modelos de `portal`

### Servicio

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `nombre` | texto (100) | Obligatorio |
| `descripcion` | texto largo | Opcional |
| `activo` | sí/no | Por defecto sí. Un servicio inactivo solo lo ve el administrador y no se puede elegir en reportes nuevos |

### Ubicacion

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `nombre` | texto (100) | Obligatorio |
| `direccion` | texto (150) | Obligatorio (ej. "Edificio A, planta baja") |
| `descripcion` | texto largo | Opcional |

### Incidencia (reporte de problema)

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `usuario` | FK → User | Quien reporta. Lo pone el servidor |
| `titulo` | texto (150) | El problema en pocas palabras |
| `servicio` | FK → Servicio | Obligatorio al crear; tiene que estar activo. Si se borra el servicio queda vacío (`SET_NULL`) |
| `descripcion` | texto largo | Obligatorio |
| `ubicacion` | FK → Ubicacion | Obligatorio al crear. Si se borra la ubicación queda vacío (`SET_NULL`) |
| `estado` | texto | `pendiente` (por defecto), `en_proceso` o `resuelto`. Solo lo cambia el admin |
| `fecha` | fecha y hora | Se pone sola al crear |

Se ordenan de la más reciente a la más antigua.

### Sugerencia

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `usuario` | FK → User | Autor. Lo pone el servidor |
| `titulo` | texto (150) | Obligatorio |
| `propuesta` | texto largo | Obligatorio |
| `fecha` | fecha y hora | Se pone sola |

### ReporteConducta

| Campo | Tipo | Reglas |
| --- | --- | --- |
| `docente` | FK → User | Quien hace el reporte. Lo pone el servidor |
| `alumno` | FK → User | A quién se reporta. **Tiene que ser una cuenta de alumno** |
| `asunto` | texto (150) | Obligatorio |
| `descripcion` | texto largo | Obligatorio |
| `gravedad` | texto | `leve` (por defecto), `moderada` o `grave` |
| `fecha` | fecha y hora | Se pone sola |

Si se borra la cuenta del docente o del alumno, se borran sus reportes (`CASCADE`).

## Migraciones

| App | Migración | Qué hace |
| --- | --- | --- |
| portal | `0001_initial` | Crea Servicio, Ubicacion, Incidencia y Sugerencia |
| portal | `0002_datos_iniciales` | Carga 4 servicios y 4 ubicaciones de ejemplo |
| portal | `0003_simplificar_servicio` | Quita campos que ya no se usan en Servicio |
| portal | `0004_reporte_conducta` | Crea ReporteConducta |
| cuentas1 | `0001_perfil` | Crea Perfil |
| cuentas1 | `0002_perfiles_existentes` | Da perfil a los usuarios que ya existían (superusuario → admin, los demás → alumno) |
| cuentas1 | `0003_datos_escolares` | Agrega nombre completo, número de control, CURP y C.C.T. |
| cuentas1 | `0004_copiar_nombre_completo` | Copia el nombre que ya tenía cada usuario a `nombre_completo` |

Para cambiar un modelo:

1. Edita el `models.py`.
2. Corre `python manage.py makemigrations`.
3. Corre `python manage.py migrate`.
4. Sube a Git el archivo nuevo de `migrations/` junto con el cambio.

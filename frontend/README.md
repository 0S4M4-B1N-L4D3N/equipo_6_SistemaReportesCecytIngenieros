# CECYTOS WEB REPORTES E INCIDENCIAS — cómo correrlo

> Documentación completa del sistema: [`docs/`](../docs/README.md)

El proyecto tiene dos partes que corren al mismo tiempo:

| Parte | Carpeta | Tecnología | Dirección |
| --- | --- | --- | --- |
| Backend (API) | `plantillas_proyecto/` | Django + Django REST Framework | http://localhost:8000/api/ |
| Frontend (sitio) | `frontend/` | React + Vite + Bootstrap | http://localhost:5173/ |

React pide y envía los datos a la API de Django. Los usuarios inician sesión con un **token**:
Django lo entrega al iniciar sesión y React lo manda en cada petición (`Authorization: Token ...`).

## Requisitos

- Python 3.12 o superior
- Node.js 20.19 o superior (en CachyOS/Arch: `sudo pacman -S nodejs npm`)

## 1. Backend (Django)

```bash
cd plantillas_proyecto
python -m venv .venv                 # solo la primera vez
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser     # solo la primera vez, para el administrador
python manage.py runserver
```

Pruebas automáticas de la API: `python manage.py test`

## 2. Frontend (React)

En **otra terminal**:

```bash
cd frontend
npm install                          # solo la primera vez
npm run dev
```

Abrir http://localhost:5173/

Si la API está en otra dirección, copiar `.env.example` como `.env` y cambiar `VITE_API_URL`.

## Versión para producción

```bash
cd frontend
npm run build        # genera la carpeta dist/ con el sitio listo
npm run preview      # la sirve en http://localhost:4173 para probarla
```

Para `npm run preview`, Django debe permitir esa dirección:
`DJANGO_CORS_ORIGINS="http://localhost:5173,http://localhost:4173" python manage.py runserver`

Variables de entorno de Django para producción: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`,
`DJANGO_ALLOWED_HOSTS` y `DJANGO_CORS_ORIGINS`.

## Rutas de la API

| Método | Ruta | Quién |
| --- | --- | --- |
| POST | `/api/auth/registro/` | Cualquiera |
| POST | `/api/auth/login/` | Cualquiera (devuelve el token) |
| POST | `/api/auth/logout/` | Con sesión (borra el token) |
| GET / PATCH | `/api/auth/perfil/` | Con sesión |
| GET | `/api/resumen/` | Con sesión (contadores del panel) |
| GET | `/api/servicios/` (`?q=texto`) | Con sesión · POST/PATCH/DELETE solo admin |
| GET | `/api/ubicaciones/` | Con sesión · POST/PATCH/DELETE solo admin |
| GET / POST | `/api/incidencias/` | Alumno/docente: solo las suyas · tutor: ve todas (sin POST) · admin: todas |
| PATCH | `/api/incidencias/<id>/estado/` | Solo admin |
| DELETE | `/api/incidencias/<id>/` | Solo admin |
| GET / POST | `/api/sugerencias/` | Alumno/docente: solo las suyas · tutor: ve todas (sin POST) · admin: todas (DELETE solo admin) |
| GET / POST / DELETE | `/api/usuarios/` | Solo admin: listar, crear con tipo de cuenta, borrar (los administradores no se borran) |
| PATCH | `/api/usuarios/<id>/rol/` | Solo admin: cambiar el tipo de cuenta |
| GET | `/api/estadisticas/` | Solo admin |
| GET / POST | `/api/conducta/` | Reportes de conducta · docente: crea y ve los suyos · alumno: ve los que recibió · tutor: ve todos · admin: todos |
| DELETE | `/api/conducta/<id>/` | El docente que lo hizo, o el admin |
| GET | `/api/alumnos/` | Docentes y admin: lista de alumnos para reportar |

## Tipos de cuenta

| Tipo | Cómo se obtiene |
| --- | --- |
| Alumno | Al registrarse en el sitio (todas las cuentas nuevas) |
| Docente | El administrador la crea o le cambia el tipo a una cuenta |
| Tutor | El administrador la crea o le cambia el tipo a una cuenta. **Solo lectura**: ve los reportes y sugerencias de todos, pero no crea ni modifica nada |
| Administrador | `python manage.py createsuperuser`, o el administrador la crea desde el sitio |

## Datos del perfil

El modelo `Perfil` (`cuentas1/models.py`) guarda además:

| Campo | Formato | Notas |
| --- | --- | --- |
| Nombre completo | Texto | Obligatorio; también se muestra como nombre del usuario |
| Número de control | Letras, números o guiones (4 a 20) | Opcional, no se repite |
| CURP | 18 caracteres, formato oficial | Opcional, no se repite, se guarda en mayúsculas |
| C.C.T. | 10 caracteres (ej. `15ECT0001K`) | Opcional (Clave de Centro de Trabajo) |

El tipo de cuenta también se guarda en `Perfil` y también se puede cambiar en http://localhost:8000/admin/

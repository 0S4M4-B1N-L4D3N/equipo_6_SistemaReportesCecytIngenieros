# 2. Instalación y ejecución

## Requisitos

| Programa | Versión | Para qué |
| --- | --- | --- |
| Python | 3.12 o superior | Correr Django |
| Node.js y npm | Node 20.19 o superior | Correr React/Vite |
| Git | cualquiera | Descargar el repositorio |

En CachyOS/Arch: `sudo pacman -S python nodejs npm git`.

## 1. Descargar el proyecto

```bash
git clone https://github.com/0S4M4-B1N-L4D3N/equipo_6_SistemaReportesCecytIngenieros.git
cd equipo_6_SistemaReportesCecytIngenieros
```

## 2. Backend (Django)

```bash
cd plantillas_proyecto
python -m venv .venv                 # solo la primera vez
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate             # crea o actualiza las tablas
python manage.py createsuperuser     # solo la primera vez: cuenta de administrador
python manage.py runserver
```

- API: http://localhost:8000/api/
- Panel de Django: http://localhost:8000/admin/

`migrate` también carga los datos iniciales: 4 servicios (Biblioteca, Laboratorio de cómputo, Enfermería, Orientación educativa) y 4 ubicaciones.

## 3. Frontend (React)

En **otra terminal**, con Django corriendo:

```bash
cd frontend
npm install                          # solo la primera vez (o cuando cambie package.json)
npm run dev
```

Abre http://localhost:5173/ e inicia sesión con el superusuario. Desde **Administración → Usuarios** puedes crear cuentas de docente, tutor o alumno.

## Comandos útiles

| Comando | Dónde | Qué hace |
| --- | --- | --- |
| `python manage.py runserver` | `plantillas_proyecto/` | Inicia la API |
| `python manage.py migrate` | `plantillas_proyecto/` | Aplica cambios pendientes a la base de datos |
| `python manage.py makemigrations` | `plantillas_proyecto/` | Crea una migración después de cambiar un `models.py` |
| `python manage.py test` | `plantillas_proyecto/` | Corre las pruebas automáticas |
| `python manage.py createsuperuser` | `plantillas_proyecto/` | Crea un administrador |
| `npm run dev` | `frontend/` | Sitio en modo desarrollo (se recarga solo al guardar) |
| `npm run build` | `frontend/` | Genera la versión final en `frontend/dist/` |
| `npm run preview` | `frontend/` | Sirve `dist/` en http://localhost:4173 para probarla |

## Configuración (variables de entorno)

### Django (`plantillas_proyecto/plantillas_proyecto/settings.py`)

| Variable | Valor por defecto | Para qué |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | una clave de desarrollo | Clave secreta. **En producción hay que poner una propia** |
| `DJANGO_DEBUG` | `1` | `0` en producción (no muestra errores detallados) |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Dominios desde donde se puede abrir la API |
| `DJANGO_CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Direcciones del sitio de React que pueden llamar a la API |

Ejemplo:

```bash
DJANGO_CORS_ORIGINS="http://localhost:5173,http://localhost:4173" python manage.py runserver
```

### React (`frontend/.env`)

| Variable | Valor por defecto | Para qué |
| --- | --- | --- |
| `VITE_API_URL` | `http://localhost:8000/api` | Dirección de la API de Django |

Para cambiarla, copia `frontend/.env.example` como `frontend/.env`. Después reinicia `npm run dev`.

## Pasar a producción

Por ahora el sistema corre en localhost. Cuando se publique en un servidor:

1. Define `DJANGO_SECRET_KEY` (una clave larga y aleatoria) y `DJANGO_DEBUG=0`.
2. Pon el dominio del servidor en `DJANGO_ALLOWED_HOSTS`.
3. Pon la dirección del sitio de React en `DJANGO_CORS_ORIGINS`.
4. En `frontend/.env`, pon `VITE_API_URL=https://<dominio-de-la-api>/api` y corre `npm run build`. Sube la carpeta `frontend/dist/` al servidor web.
5. Corre `python manage.py collectstatic` para los estilos de `/admin/`.
6. Corre Django con un servidor de producción (por ejemplo gunicorn) en lugar de `runserver`.

## Problemas comunes

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| "No se pudo conectar con el servidor. ¿Está corriendo Django?" | Django no está encendido o `VITE_API_URL` es incorrecta | Corre `python manage.py runserver` y revisa `frontend/.env` |
| Error de CORS en la consola del navegador | El sitio se abrió desde una dirección que no está en `DJANGO_CORS_ORIGINS` | Agrega esa dirección a la variable |
| `no such table` o `no such column` | Faltan migraciones | `python manage.py migrate` |
| `ModuleNotFoundError: rest_framework` | No se instalaron los paquetes o el `.venv` no está activado | `source .venv/bin/activate` y `pip install -r requirements.txt` |
| `npm run dev` falla con un error de versión | Node.js es muy viejo | Instala Node 20.19 o superior |
| Te saca al login de repente | El token ya no existe (cerraste sesión en otro lado o se borró la base) | Vuelve a iniciar sesión |

# CECYTOS WEB REPORTES E INCIDENCIAS

**Repositorio:** `equipo_6_SistemaReportesCecytIngenieros`

Sistema de reportes de inasistencias, actitudinales y académicos. Es un proyecto académico desarrollado para concentrar en un solo lugar:

- reportes de **problemas** en los servicios del plantel (incidencias),
- **sugerencias** de mejora,
- reportes de **conducta** que los docentes hacen de sus alumnos.

Tiene cuatro tipos de cuenta: **alumno**, **docente**, **tutor** (solo lectura) y **administrador**.

## Tecnologías

- **Backend:** Python, Django 6.1 y Django REST Framework (API con autenticación por token), SQLite
- **Frontend:** React 19, Vite 8 y Bootstrap 5
- **Herramientas:** GitHub (repositorio) y Visual Studio Code

## Cómo correrlo

```bash
# Terminal 1 — API (Django)
cd plantillas_proyecto
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

# Terminal 2 — sitio (React)
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173/

## Documentación

Toda la documentación está en la carpeta [`docs/`](docs/README.md):

1. [Arquitectura](docs/01-arquitectura.md)
2. [Instalación y ejecución](docs/02-instalacion.md)
3. [Roles y permisos](docs/03-roles-y-permisos.md)
4. [Base de datos](docs/04-base-de-datos.md)
5. [API](docs/05-api.md)
6. [Frontend](docs/06-frontend.md)
7. [Pruebas](docs/07-pruebas.md)
8. [Guía de uso](docs/08-guia-de-uso.md)

## Autores y desarrolladores — Equipo 6

- David Suárez Huerta
- José Bryan
- Mario Sánchez
- Ingrid Yoatzy
- Héctor Daniel Venta

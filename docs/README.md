# Documentación — CECYTOS WEB REPORTES E INCIDENCIAS

Sistema web para concentrar los reportes de un plantel CECyT:

- reportes de **problemas** en los servicios de la escuela (incidencias),
- **sugerencias** de mejora,
- reportes de **conducta** que los docentes hacen de sus alumnos.

Cuenta con cuatro tipos de cuenta (alumno, docente, tutor y administrador). Cada uno ve y puede hacer cosas distintas.

## Contenido

| # | Documento | De qué trata |
| --- | --- | --- |
| 1 | [Arquitectura](01-arquitectura.md) | Cómo está armado el sistema, tecnologías y carpetas |
| 2 | [Instalación y ejecución](02-instalacion.md) | Cómo correrlo en tu computadora y qué cambiar para producción |
| 3 | [Roles y permisos](03-roles-y-permisos.md) | Qué puede hacer cada tipo de cuenta |
| 4 | [Base de datos](04-base-de-datos.md) | Modelos, campos, relaciones y migraciones |
| 5 | [API](05-api.md) | Todas las rutas de la API con ejemplos de petición y respuesta |
| 6 | [Frontend](06-frontend.md) | Páginas de React, componentes, sesión y estilos |
| 7 | [Pruebas](07-pruebas.md) | Pruebas automáticas y cómo correrlas |
| 8 | [Guía de uso](08-guia-de-uso.md) | Cómo se usa el sitio con cada tipo de cuenta |

## Resumen rápido

```text
Navegador ──► React (frontend/, puerto 5173) ──fetch + Token──► Django REST (plantillas_proyecto/, puerto 8000) ──► SQLite
```

Para correrlo:

```bash
# Terminal 1 — API
cd plantillas_proyecto && source .venv/bin/activate
python manage.py migrate && python manage.py runserver

# Terminal 2 — sitio
cd frontend && npm install && npm run dev
```

Después abre http://localhost:5173/

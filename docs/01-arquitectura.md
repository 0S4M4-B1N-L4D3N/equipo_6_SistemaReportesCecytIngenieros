# 1. Arquitectura

## Cómo funciona

El sistema está dividido en dos programas que corren al mismo tiempo:

| Parte | Carpeta | Qué hace | Dirección local |
| --- | --- | --- | --- |
| **Backend** (API) | `plantillas_proyecto/` | Guarda los datos, revisa permisos y responde en JSON | http://localhost:8000/api/ |
| **Frontend** (sitio) | `frontend/` | Lo que ve el usuario: pantallas, formularios y tablas | http://localhost:5173/ |

```mermaid
flowchart LR
    U[Usuario en el navegador] --> R[React + Vite<br/>frontend/]
    R -- "fetch JSON<br/>Authorization: Token ..." --> D[Django REST Framework<br/>plantillas_proyecto/]
    D --> DB[(SQLite<br/>db.sqlite3)]
    A[Administrador] --> DA[/admin/ de Django/]
    DA --> DB
```

1. El usuario abre el sitio de React.
2. Al iniciar sesión, React manda correo y contraseña a `POST /api/auth/login/`.
3. Django responde con un **token**. React lo guarda en `localStorage`.
4. En cada petición siguiente, React manda el encabezado `Authorization: Token <token>`.
5. Django identifica al usuario con el token, revisa su **rol** y decide qué datos le devuelve y qué le deja hacer.
6. Al cerrar sesión, Django borra el token y deja de servir.

Django **no** dibuja páginas (no usa plantillas HTML). Solo responde JSON. La única página que dibuja es el panel `/admin/` que Django trae incluido.

> La seguridad está en Django. React oculta botones según el rol para que el sitio sea cómodo de usar, pero aunque alguien llame a la API directamente, Django rechaza lo que su rol no permite (responde 403).

## Tecnologías

| Capa | Tecnología | Versión |
| --- | --- | --- |
| Lenguaje backend | Python | 3.12 o superior |
| Framework backend | Django | 6.1.3 |
| API | Django REST Framework (con `authtoken`) | 3.18.3 |
| Permitir llamadas desde React | django-cors-headers | 4.9.0 |
| Base de datos | SQLite | incluida en Python |
| Librería de interfaz | React | 19 |
| Rutas del sitio | react-router-dom | 7 |
| Servidor de desarrollo y compilación | Vite | 8 |
| Estilos | Bootstrap 5.3 + Bootstrap Icons + `estilos.css` | — |
| Entorno de ejecución del frontend | Node.js | 20.19 o superior |

## Estructura de carpetas

```text
repo proyecto/
├── README.md                     Presentación del proyecto
├── docs/                         Esta documentación
├── plantillas_proyecto/          BACKEND (Django)
│   ├── manage.py                 Comandos: runserver, migrate, test, createsuperuser...
│   ├── requirements.txt          Paquetes de Python
│   ├── db.sqlite3                Base de datos (se crea con migrate)
│   ├── plantillas_proyecto/      Configuración del proyecto
│   │   ├── settings.py           Apps, base de datos, DRF, CORS, idioma y zona horaria
│   │   └── urls.py               /admin/, /api/auth/ y /api/
│   ├── cuentas1/                 App de CUENTAS
│   │   ├── models.py             Perfil (rol + datos escolares) y funciones es_admin/es_tutor/es_docente
│   │   ├── serializers.py        Registro, login, datos del perfil
│   │   ├── api.py                Vistas: registro, login, logout, perfil
│   │   ├── urls.py               Rutas /api/auth/...
│   │   ├── admin.py              Perfil dentro de cada usuario en /admin/
│   │   ├── tests.py              Pruebas de cuentas
│   │   └── migrations/           Cambios de la base de datos
│   └── portal/                   App del PORTAL
│       ├── models.py             Servicio, Ubicacion, Incidencia, Sugerencia, ReporteConducta
│       ├── serializers.py        Conversión a JSON y validaciones
│       ├── permissions.py        EsAdmin, LecturaOAdmin, NoEsTutor, DocenteOAdmin
│       ├── api.py                ViewSets y vistas de la API
│       ├── urls.py               Rutas /api/...
│       ├── admin.py              Modelos en /admin/
│       ├── tests.py              Pruebas de la API
│       └── migrations/
└── frontend/                     FRONTEND (React + Vite)
    ├── index.html                Página base (título de la pestaña)
    ├── package.json              Paquetes y comandos (dev, build, preview)
    ├── vite.config.js            Configuración de Vite (puerto 5173)
    ├── .env.example              Dirección de la API (VITE_API_URL)
    └── src/
        ├── main.jsx              Arranque: Bootstrap, rutas y sesión
        ├── App.jsx               Tabla de rutas (qué página va en cada dirección)
        ├── api.js                Función api() para hablar con Django
        ├── estilos.css           Colores y estilos propios
        ├── contexto/AuthContext.jsx   Sesión: token, usuario, login y logout
        ├── componentes/          Plantillas y piezas reutilizables
        └── paginas/              Una pantalla por archivo (admin/ = panel de administración)
```

## Apps de Django

| App | Responsabilidad |
| --- | --- |
| `cuentas1` | Usuarios: registro, inicio y cierre de sesión, tipo de cuenta (rol) y datos escolares |
| `portal` | Todo lo demás: servicios, ubicaciones, reportes de problemas, sugerencias, reportes de conducta, panel y estadísticas |

El rol de un usuario se consulta siempre con las funciones de `cuentas1/models.py`
(`rol_de`, `es_admin`, `es_tutor`, `es_docente`). Así la regla "un superusuario siempre es administrador" vive en un solo lugar.

# 6. Frontend (React + Vite)

Carpeta: `frontend/`. Es una aplicación de una sola página (SPA). Vite la sirve en desarrollo (`npm run dev`) y la compila a `frontend/dist/` para producción (`npm run build`).

## Cómo arranca

```text
index.html  ─►  src/main.jsx  ─►  <BrowserRouter>        (rutas)
                                   └─ <AuthProvider>     (sesión)
                                       └─ <App />        (tabla de rutas)
                                           └─ Layout ─► Página
```

- `index.html`: el título de la pestaña y el `<div id="root">`.
- `main.jsx`: importa Bootstrap, Bootstrap Icons y `estilos.css`, y monta la app.
- `App.jsx`: la tabla de rutas, es decir, qué página se dibuja en cada dirección.

## Páginas (rutas)

| Ruta | Archivo | Acceso | Qué muestra |
| --- | --- | --- | --- |
| `/` | `paginas/Inicio.jsx` | Público | Bienvenida y botón para entrar |
| `/login` | `paginas/Login.jsx` | Público | Iniciar sesión |
| `/registro` | `paginas/Registro.jsx` | Público | Crear cuenta de alumno |
| `/panel` | `paginas/Panel.jsx` | Con sesión | Tarjetas con contadores y accesos |
| `/reportes` | `paginas/Reportes.jsx` | Con sesión | Reportar un problema y ver reportes |
| `/sugerencias` | `paginas/Sugerencias.jsx` | Con sesión | Enviar y ver sugerencias |
| `/conducta` | `paginas/Conducta.jsx` | Con sesión | Reportes de conducta (según el rol) |
| `/servicios` | `paginas/Servicios.jsx` | Con sesión | Servicios con buscador |
| `/ubicaciones` | `paginas/Ubicaciones.jsx` | Con sesión | Lugares del plantel |
| `/perfil` | `paginas/Perfil.jsx` | Con sesión | Datos escolares del usuario |
| `/administracion` | `paginas/admin/Estadisticas.jsx` | Admin | Totales del sistema |
| `/administracion/usuarios` | `paginas/admin/Usuarios.jsx` | Admin | Crear cuentas, cambiar rol, borrar |
| `/administracion/servicios` | `paginas/admin/ServiciosAdmin.jsx` | Admin | Administrar servicios |
| `/administracion/problemas` | `paginas/admin/Problemas.jsx` | Admin | Todos los reportes; cambiar estado y borrar |
| `/administracion/ubicaciones` | `paginas/admin/UbicacionesAdmin.jsx` | Admin | Administrar ubicaciones |
| `/administracion/sugerencias` | `paginas/admin/SugerenciasAdmin.jsx` | Admin | Todas las sugerencias |
| `/administracion/conducta` | `paginas/Conducta.jsx` | Admin | Reportes de conducta (la misma página, dentro del panel) |
| cualquier otra | `NoEncontrada` en `App.jsx` | Público | "Página no encontrada" |

## Componentes

| Archivo | Componente | Para qué |
| --- | --- | --- |
| `componentes/LayoutPrincipal.jsx` | `LayoutPrincipal` | Barra superior con el nombre del sitio, el menú y la etiqueta del rol. `<Outlet />` dibuja la página actual |
| `componentes/LayoutAdmin.jsx` | `LayoutAdmin` | Menú lateral del panel de administración |
| `componentes/RutasProtegidas.jsx` | `RutaPrivada` | Si no hay sesión, manda a `/login` y después regresa a la página que se pedía |
| | `RutaAdmin` | Si no eres admin, te regresa a `/panel` |
| `componentes/Comunes.jsx` | `Campo` | Etiqueta + input + mensaje de error de Django debajo |
| | `Alerta` | Mensaje de éxito o error (Bootstrap `alert`) |
| | `Cargando` | Indicador de carga |
| | `Estado` | Etiqueta de color del estado de un reporte |

## Sesión (`contexto/AuthContext.jsx`)

`AuthProvider` comparte con todas las páginas:

| Valor | Qué es |
| --- | --- |
| `usuario` | Datos del usuario (el objeto de `/api/auth/perfil/`) o `null` si no hay sesión |
| `login(correo, contrasena)` | Llama a `/api/auth/login/`, guarda el token y el usuario |
| `logout()` | Llama a `/api/auth/logout/` y borra todo del navegador |
| `guardarUsuario(datos)` | Actualiza el usuario (por ejemplo, después de editar el perfil) |

Se usa así en cualquier página:

```jsx
const { usuario, logout } = useAuth()
if (usuario.rol === 'tutor') { /* solo lectura */ }
```

En `localStorage` se guardan dos cosas: `token` y `usuario`. Al abrir el sitio se vuelve a pedir `/api/auth/perfil/` para tener el rol actualizado.

## Conexión con Django (`api.js`)

Todas las páginas usan la misma función:

```js
import { api, mensajeDeError } from '../api'

const lista = await api('/incidencias/')                                        // GET
await api('/sugerencias/', { method: 'POST', datos: { titulo, propuesta } })    // POST
await api(`/incidencias/${id}/estado/`, { method: 'PATCH', datos: { estado } }) // PATCH
```

`api()` hace lo siguiente:

- Agrega `Authorization: Token ...` si hay sesión.
- Convierte los datos a JSON y la respuesta de vuelta.
- Si Django responde **401**, cierra la sesión y manda al login.
- Si la respuesta es un error, lanza un `Error` con `status` y `datos`. `datos` trae los errores por campo, `{campo: ['mensaje']}`, que `Campo` muestra debajo de cada input.

`mensajeDeError(error)` convierte el error en un texto para mostrar. Si Django no responde, el texto es "No se pudo conectar con el servidor. ¿Está corriendo Django?".

`formatearFecha(iso)` muestra las fechas como `dd/mm/aa`.

La dirección de la API sale de `VITE_API_URL`; si no está definida, se usa `http://localhost:8000/api`.

## Estilos (`estilos.css`)

Bootstrap 5 pone la base. `estilos.css` va después y define el diseño del sitio (basado en el documento de interfaces):

| Variable | Color | Uso |
| --- | --- | --- |
| `--fondo` | `#dcdbdd` | Fondo de la página |
| `--tarjeta` | `#ecebed` | Tarjetas |
| `--oscuro` | `#1f1b24` | Botones oscuros |
| `--ciruela` | `#2a1233` | Nombre del sitio, bloque de bienvenida |
| `--rosa` | `#ecc9db` | Botones rosas |
| `--rosa-texto` | `#9b3f6c` | Textos y bordes de acento |

Clases propias importantes:

| Clase | Para qué |
| --- | --- |
| `.topbar`, `.marca` | Barra superior y nombre del sitio |
| `.hero` | Bloque de bienvenida del inicio |
| `.tarjeta`, `.tarjeta-link` | Tarjetas del panel |
| `.btn-rosa`, `.btn-oscuro`, `.btn-linea` | Botones del diseño |
| `.sidebar`, `.admin-layout` | Panel de administración |
| `.rol-alumno`, `.rol-docente`, `.rol-tutor`, `.rol-admin` | Etiqueta de color del tipo de cuenta |
| `.estado-pendiente`, `.estado-en_proceso`, `.estado-resuelto` | Etiqueta del estado de un reporte |
| `.gravedad-leve`, `.gravedad-moderada`, `.gravedad-grave` | Etiqueta de gravedad de un reporte de conducta |

## Cómo agregar una página nueva

1. Crea `src/paginas/MiPagina.jsx` con un `export default function MiPagina() { ... }`.
2. Impórtala en `App.jsx` y agrega `<Route path="/mi-pagina" element={<MiPagina />} />`. Ponla dentro de `RutaPrivada` si pide sesión.
3. Usa `api()` para los datos y `useAuth()` si depende del rol.
4. Agrega un enlace en `Panel.jsx` o en el menú de `LayoutPrincipal.jsx` / `LayoutAdmin.jsx`.
5. Si la página necesita datos nuevos, crea primero el modelo, el serializer, la vista y la ruta en Django, y agrega una prueba en `tests.py`.

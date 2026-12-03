# 8. Guía de uso

Cómo se usa el sitio con cada tipo de cuenta. La etiqueta de color junto a "Cerrar sesión", arriba a la derecha, indica con qué tipo de cuenta entraste.

## Para todos

- **Crear cuenta**: "Registrarse" → nombre completo, correo y contraseña (mínimo 8 caracteres). El número de control y la CURP son opcionales. Las cuentas nuevas son de **alumno**.
- **Entrar**: "Iniciar sesión" con tu correo y contraseña. Llegas a **Mi panel**.
- **Mi panel**: tarjetas con tus contadores y accesos a Reportes, Sugerencias, Conducta, Servicios, Ubicaciones y Perfil.
- **Mi perfil**: completa o corrige tu nombre completo, número de control, CURP y C.C.T. Se pueden escribir en minúsculas, porque se guardan en mayúsculas.
- **Salir**: "Cerrar sesión". La sesión se cierra también en el servidor.

## Alumno

| Quiero... | Dónde |
| --- | --- |
| Reportar un problema (por ejemplo, no hay internet en el laboratorio) | Panel → **Reportes** → elige el servicio y la ubicación, escribe el problema y envíalo |
| Ver cómo va mi reporte | **Reportes**: cada reporte muestra su estado (*Pendiente*, *En proceso*, *Resuelto*) |
| Proponer una mejora | Panel → **Sugerencias** |
| Ver si tengo reportes de conducta | Panel → **Conducta**: asunto, gravedad, descripción, fecha y docente que lo hizo |
| Buscar un servicio | Panel → **Servicios**: el buscador filtra mientras escribes |

Solo ves **tus** reportes y **tus** sugerencias.

## Docente

Tiene todo lo del alumno, más los **reportes de conducta**:

1. Panel → **Conducta** (botón "Hacer un reporte").
2. Elige al alumno. Junto al nombre aparece su número de control.
3. Escribe el asunto, elige la gravedad (*Leve*, *Moderada* o *Grave*) y describe lo que pasó.
4. Envíalo. El reporte aparece en tu lista y el alumno lo ve en su sección de Conducta.

Puedes borrar los reportes que tú hiciste. No ves los de otros docentes.

## Tutor (solo lectura)

- Ve **todos** los reportes de problemas, **todas** las sugerencias y **todos** los reportes de conducta, con el nombre de quién los hizo.
- Los contadores del panel muestran los totales de todos.
- **No** aparece ningún formulario ni botón para crear, editar o borrar. Tampoco puede cambiar los datos de su perfil.

## Administrador

Entra por el enlace **Administración** de la barra superior. El menú lateral tiene estas secciones:

| Sección | Qué se hace |
| --- | --- |
| **Estadísticas** | Totales: usuarios (por tipo de cuenta), servicios, problemas, ubicaciones, sugerencias y reportes de conducta |
| **Usuarios** | "Nuevo usuario": crear una cuenta eligiendo el tipo y llenando sus datos escolares. Cambiar el tipo de cualquier cuenta con el selector de la tabla. Borrar cuentas (las de administrador no se pueden borrar) |
| **Servicios** | Crear, editar, activar o desactivar y borrar servicios. Los inactivos no se pueden elegir en reportes nuevos |
| **Problemas** | Todos los reportes. Cambiar el estado con el selector o borrarlos |
| **Ubicaciones** | Crear, editar y borrar lugares |
| **Sugerencias** | Leer todas las propuestas y borrarlas |
| **Conducta** | Ver todos los reportes de conducta; también puede hacerlos y borrarlos |

"Volver al portal" regresa a Mi panel.

### Primer uso del sistema

1. En la terminal: `python manage.py createsuperuser`. Esa es la primera cuenta de administrador.
2. Entra al sitio con esa cuenta → Administración → **Usuarios** → crea las cuentas de los docentes y tutores.
3. Los alumnos se registran solos desde "Registrarse".
4. Revisa **Servicios** y **Ubicaciones** y ajústalos a tu plantel. Vienen 4 de ejemplo de cada uno.

### Panel de Django (`/admin/`)

http://localhost:8000/admin/ es el panel que trae Django. Sirve para casos especiales, como cambiar una contraseña o corregir datos directamente. Ahí el tipo de cuenta y los datos escolares aparecen dentro de cada usuario, en la sección "Perfil".

// =====================================================================
//  Conexión con la API de Django
//  Todas las pantallas usan la función api() para pedir o enviar datos.
// =====================================================================
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export async function api(ruta, { method = 'GET', datos } = {}) {
  const headers = { 'Content-Type': 'application/json' }

  // Si el usuario inició sesión, se manda su token en cada petición
  const token = localStorage.getItem('token')
  if (token) headers.Authorization = `Token ${token}`

  const respuesta = await fetch(API_URL + ruta, {
    method,
    headers,
    body: datos ? JSON.stringify(datos) : undefined,
  })

  // Token vencido o borrado: se cierra la sesión en el navegador
  if (respuesta.status === 401 && token) {
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')
    window.location.href = '/login'
  }

  if (respuesta.status === 204) return null          // respuesta sin contenido (por ejemplo, al borrar)

  const cuerpo = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    const error = new Error('Error ' + respuesta.status)
    error.status = respuesta.status
    error.datos = cuerpo || {}                        // errores de Django: { campo: ['mensaje'] }
    throw error
  }
  return cuerpo
}

// Convierte un error de la API en un texto para mostrar
export function mensajeDeError(error) {
  const d = error.datos || {}
  if (d.detail) return d.detail
  if (d.non_field_errors) return d.non_field_errors.join(' ')
  if (!error.status) return 'No se pudo conectar con el servidor. ¿Está corriendo Django?'
  return 'Revisa los datos marcados.'
}

export function formatearFecha(iso) {
  return new Date(iso).toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit', year: '2-digit' })
}

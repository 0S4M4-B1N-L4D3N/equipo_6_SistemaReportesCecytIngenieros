// =====================================================================
//  Conexión con la API de Django
//  Todas las pantallas usan la función api() para pedir o enviar datos.
//
//  CÓMO FUNCIONA
//    const lista = await api('/incidencias/')                                  -> GET
//    await api('/sugerencias/', { method: 'POST', datos: { titulo, propuesta } }) -> POST
//  1. Arma la dirección completa: API_URL + ruta
//  2. Agrega el token del usuario (si inició sesión)
//  3. Hace la petición con fetch() y convierte la respuesta de JSON a objeto
//  4. Si Django responde con error, lanza una excepción que la página atrapa con try/catch
// =====================================================================

// import.meta.env.VITE_API_URL viene del archivo frontend/.env (Vite lo lee al arrancar).
// Si no existe, se usa la dirección de Django en tu computadora.
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

// async: la función devuelve una promesa; quien la llama usa "await" para esperar el resultado.
// { method = 'GET', datos } = {}  -> parámetros opcionales con valor por defecto
export async function api(ruta, { method = 'GET', datos } = {}) {
  const headers = { 'Content-Type': 'application/json' }      // le dice a Django que mandamos JSON

  // Si el usuario inició sesión, se manda su token en cada petición
  // (AuthContext lo guardó en localStorage al hacer login)
  const token = localStorage.getItem('token')
  if (token) headers.Authorization = `Token ${token}`

  // fetch() es la función del navegador para hacer peticiones HTTP
  const respuesta = await fetch(API_URL + ruta, {
    method,
    headers,
    body: datos ? JSON.stringify(datos) : undefined,   // objeto JS -> texto JSON (GET no lleva cuerpo)
  })

  // Token vencido o borrado: se cierra la sesión en el navegador
  // (pasa, por ejemplo, si se cerró sesión en otro lado o se borró la base de datos)
  if (respuesta.status === 401 && token) {
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')
    window.location.href = '/login'       // recarga completa: el AuthContext empieza sin usuario
  }

  if (respuesta.status === 204) return null          // respuesta sin contenido (por ejemplo, al borrar)

  // .catch(() => null): si la respuesta no es JSON (por ejemplo, una página de error HTML) no truena
  const cuerpo = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {                                // ok = código 200-299
    const error = new Error('Error ' + respuesta.status)
    error.status = respuesta.status
    error.datos = cuerpo || {}                        // errores de Django: { campo: ['mensaje'] }
    throw error                                       // lo atrapa el try/catch de la página
  }
  return cuerpo
}

// Convierte un error de la API en un texto para mostrar
// Django puede responder de tres formas:
//   { detail: '...' }                 -> error general (403, 404...)
//   { non_field_errors: ['...'] }     -> error que no es de un campo (ej. login incorrecto)
//   { campo: ['...'] }                -> error de un campo (se muestra bajo el input con <Campo>)
export function mensajeDeError(error) {
  const d = error.datos || {}
  if (d.detail) return d.detail
  if (d.non_field_errors) return d.non_field_errors.join(' ')
  // Sin status: fetch() ni siquiera pudo conectar (Django apagado o dirección mal)
  if (!error.status) return 'No se pudo conectar con el servidor. ¿Está corriendo Django?'
  return 'Revisa los datos marcados.'
}

// Django manda fechas en formato ISO ("2026-12-02T20:48:24-06:00"); esto las muestra como 02/12/26
export function formatearFecha(iso) {
  return new Date(iso).toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit', year: '2-digit' })
}

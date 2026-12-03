// =====================================================================
//  Panel del usuario (/panel)
//  Tarjetas con contadores de GET /api/resumen/: reportes, sugerencias y conducta.
//  El texto cambia según el rol (alumno, docente, tutor o administrador).
//
//  CÓMO FUNCIONA
//  1. Se dibuja de inmediato con guiones (–) en los contadores.
//  2. useEffect pide /api/resumen/ al abrir la página.
//  3. Cuando llega la respuesta, setResumen guarda los números y React vuelve a dibujar.
//  Django ya calcula qué contar según el rol; aquí solo cambian los textos.
// =====================================================================
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../contexto/AuthContext'

// Lo que cuenta la tarjeta de conducta según el tipo de cuenta
const TEXTO_CONDUCTA = {
  alumno: 'Reportes de conducta que he recibido',
  docente: 'Reportes de conducta que he hecho',
  tutor: 'Reportes de conducta de los alumnos',
  admin: 'Reportes de conducta en total',
}

export default function Panel() {
  const { usuario } = useAuth()
  const tutor = usuario.rol === 'tutor'     // el tutor ve los totales de todos los alumnos
  const [resumen, setResumen] = useState({ incidencias: '–', sugerencias: '–', conducta: '–' })

  // [] = solo una vez al abrir la página. Si falla, se quedan los guiones (catch vacío)
  useEffect(() => {
    api('/resumen/').then(setResumen).catch(() => {})
  }, [])

  return (
    <>
      {/* {' '} agrega un espacio que JSX quitaría al cambiar de línea */}
      <h1 className="h4 mb-4">
        Panel de {(usuario.rol_display || 'usuario').toLowerCase()}:{' '}
        <span className="texto-rosa">({usuario.nombre || usuario.username})</span>
      </h1>

      {/* ---- Fila 1: tres tarjetas con contadores (grid de Bootstrap: col-md-4 = un tercio) ---- */}
      <div className="row g-3 mb-3">
        <div className="col-md-4">
          <div className="tarjeta p-3 h-100 d-flex flex-column">
            <span className="etiqueta-chica">{tutor ? 'Problemas reportados por los alumnos' : 'Mis problemas reportados'}</span>
            <span className="numero-grande my-2">{resumen.incidencias}</span>
            <div className="mt-auto"><Link to="/reportes" className="btn btn-linea btn-sm">{tutor ? 'Ver reportes' : 'Gestionar reportes'}</Link></div>
          </div>
        </div>
        <div className="col-md-4">
          <div className="tarjeta p-3 h-100 d-flex flex-column">
            <span className="etiqueta-chica">{tutor ? 'Sugerencias verdes de los alumnos' : 'Mis sugerencias verdes'}</span>
            <span className="numero-grande my-2">{resumen.sugerencias}</span>
            <div className="mt-auto"><Link to="/sugerencias" className="btn btn-linea btn-sm">{tutor ? 'Ver sugerencias' : 'Añadir sugerencia'}</Link></div>
          </div>
        </div>
        <div className="col-md-4">
          <div className="tarjeta p-3 h-100 d-flex flex-column">
            {/* Busca el texto del rol en TEXTO_CONDUCTA; si no está, usa el de admin */}
            <span className="etiqueta-chica">{TEXTO_CONDUCTA[usuario.rol] || TEXTO_CONDUCTA.admin}</span>
            <span className="numero-grande my-2">{resumen.conducta}</span>
            <div className="mt-auto">
              <Link to="/conducta" className="btn btn-linea btn-sm">
                {usuario.rol === 'docente' ? 'Hacer un reporte' : 'Ver reportes'}
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* ---- Fila 2: accesos directos (toda la tarjeta es un enlace) ---- */}
      <div className="row g-3">
        <div className="col-md-4">
          <Link to="/servicios" className="tarjeta tarjeta-link">
            <span className="icono-rosa"><i className="bi bi-gear"></i></span>
            <span className="d-flex justify-content-between">Catálogo de servicios <i className="bi bi-arrow-right"></i></span>
          </Link>
        </div>
        <div className="col-md-4">
          <Link to="/ubicaciones" className="tarjeta tarjeta-link">
            <span className="icono-rosa"><i className="bi bi-map"></i></span>
            <span className="d-flex justify-content-between">Ubicaciones del campus <i className="bi bi-arrow-right"></i></span>
          </Link>
        </div>
        <div className="col-md-4">
          <Link to="/perfil" className="tarjeta tarjeta-link">
            <span className="icono-rosa"><i className="bi bi-person-gear"></i></span>
            <span className="d-flex justify-content-between">Configuración del perfil <i className="bi bi-arrow-right"></i></span>
          </Link>
        </div>
      </div>

      {/* Avisos que solo aparecen para ciertos roles */}
      {tutor && (
        <div className="alert alert-light border mt-4">
          <i className="bi bi-eye"></i> Tu cuenta de tutor es de <strong>solo lectura</strong>: puedes ver los reportes
          y sugerencias de todos los alumnos, pero no crear ni modificar nada.
        </div>
      )}

      {usuario.es_admin && (
        <div className="alert alert-light border mt-4 d-flex justify-content-between align-items-center">
          <span><i className="bi bi-shield-lock"></i> Tienes permisos de administrador.</span>
          <Link to="/administracion" className="btn btn-oscuro btn-sm">Ir a administración</Link>
        </div>
      )}
    </>
  )
}

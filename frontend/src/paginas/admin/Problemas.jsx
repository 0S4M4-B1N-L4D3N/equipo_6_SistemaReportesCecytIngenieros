// =====================================================================
//  Administración · Problemas
//  Todos los reportes de problemas. Cambiar estado (PATCH /api/incidencias/<id>/estado/) y borrar.
//
//  CÓMO FUNCIONA
//  Como el usuario es admin, GET /api/incidencias/ devuelve TODOS los reportes.
//  Cada fila tiene un <select> con el estado: al cambiarlo se manda el PATCH de
//  inmediato (no hay botón de guardar) y la fila se reemplaza con la respuesta de Django.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../../api'
import { Alerta, Cargando } from '../../componentes/Comunes'

const ESTADOS = [
  { valor: 'pendiente', texto: 'Pendiente' },
  { valor: 'en_proceso', texto: 'En proceso' },
  { valor: 'resuelto', texto: 'Resuelto' },
]

export default function Problemas() {
  const [incidencias, setIncidencias] = useState(null)
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/incidencias/').then(setIncidencias)
  }, [])

  // El estado se cambia desde la misma tabla
  async function cambiarEstado(inc, estado) {
    try {
      const actualizada = await api(`/incidencias/${inc.id}/estado/`, { method: 'PATCH', datos: { estado } })
      // map devuelve la misma lista pero con la fila cambiada reemplazada por la versión nueva
      setIncidencias(incidencias.map((x) => (x.id === inc.id ? actualizada : x)))
      setAlerta({ tipo: 'success', texto: `"${inc.titulo}" ahora está: ${actualizada.estado_display}.` })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  async function eliminar(inc) {
    if (!window.confirm(`¿Eliminar el reporte "${inc.titulo}"?`)) return
    try {
      await api(`/incidencias/${inc.id}/`, { method: 'DELETE' })
      setIncidencias(incidencias.filter((x) => x.id !== inc.id))
      setAlerta({ tipo: 'success', texto: 'Reporte eliminado.' })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  if (!incidencias) return <Cargando />

  return (
    <>
      <h1 className="h4 mb-4">Control de incidencias levantadas</h1>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />
      <div className="tarjeta">
        <table className="table tabla">
          <thead><tr><th>Usuario</th><th>Asunto</th><th>Servicio destino</th><th>Estado</th><th>Fecha</th><th>Acciones</th></tr></thead>
          <tbody>
            {incidencias.map((inc) => (
              <tr key={inc.id}>
                <td>{inc.usuario_nombre}</td>
                <td className="fw-semibold" title={inc.descripcion}>{inc.titulo}</td>
                <td>{inc.servicio_nombre || '—'}</td>
                <td>
                  {/* sel-pendiente / sel-en_proceso / sel-resuelto colorean el select (estilos.css) */}
                  <select className={`form-select form-select-sm select-estado sel-${inc.estado}`}
                          value={inc.estado} onChange={(e) => cambiarEstado(inc, e.target.value)}
                          aria-label={`Estado de ${inc.titulo}`}>
                    {ESTADOS.map((e) => <option key={e.valor} value={e.valor}>{e.texto}</option>)}
                  </select>
                </td>
                <td>{formatearFecha(inc.fecha)}</td>
                <td>
                  <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(inc)}>
                    <i className="bi bi-trash"></i>
                  </button>
                </td>
              </tr>
            ))}
            {incidencias.length === 0 && (
              <tr><td colSpan={6} className="text-center text-body-secondary">No hay incidencias reportadas.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  )
}

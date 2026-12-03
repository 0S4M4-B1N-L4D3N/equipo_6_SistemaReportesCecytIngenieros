// =====================================================================
//  Administración · Sugerencias
//  Todas las sugerencias con su autor; el administrador las puede borrar.
//
//  CÓMO FUNCIONA
//  GET /api/sugerencias/ devuelve TODAS porque el usuario es admin (Django filtra por rol).
//  Se muestran como tarjetas; el botón de basura llama DELETE y quita la tarjeta.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../../api'
import { Alerta, Cargando } from '../../componentes/Comunes'

export default function SugerenciasAdmin() {
  const [sugerencias, setSugerencias] = useState(null)
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/sugerencias/').then(setSugerencias)
  }, [])

  async function eliminar(s) {
    if (!window.confirm(`¿Eliminar la sugerencia "${s.titulo}"?`)) return
    try {
      await api(`/sugerencias/${s.id}/`, { method: 'DELETE' })
      setSugerencias(sugerencias.filter((x) => x.id !== s.id))     // quita la tarjeta borrada
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  if (!sugerencias) return <Cargando />

  return (
    <>
      <h1 className="h4 mb-4">Buzón de sugerencias para el desarrollo humano y ambiental</h1>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />
      <div className="row g-3">
        {sugerencias.map((s) => (
          <div className="col-lg-6" key={s.id}>
            <div className="tarjeta p-3 h-100">
              <div className="d-flex justify-content-between">
                <h2 className="h6">{s.titulo}</h2>
                <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(s)}>
                  <i className="bi bi-trash"></i>
                </button>
              </div>
              <p className="small text-body-secondary">{s.propuesta}</p>
              <div className="d-flex justify-content-between border-top pt-2 small">
                <span><i className="bi bi-person-circle"></i> {s.usuario_nombre}</span>
                <span className="text-body-secondary">{formatearFecha(s.fecha)}</span>
              </div>
            </div>
          </div>
        ))}
        {sugerencias.length === 0 && <p className="text-body-secondary">El buzón está vacío.</p>}
      </div>
    </>
  )
}

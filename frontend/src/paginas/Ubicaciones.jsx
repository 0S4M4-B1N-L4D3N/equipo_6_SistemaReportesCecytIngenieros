// =====================================================================
//  Ubicaciones (/ubicaciones)
//  Lista de lugares del plantel (GET /api/ubicaciones/).
// =====================================================================
import { useEffect, useState } from 'react'
import { api } from '../api'
import { Cargando } from '../componentes/Comunes'

export default function Ubicaciones() {
  const [ubicaciones, setUbicaciones] = useState(null)

  useEffect(() => {
    api('/ubicaciones/').then(setUbicaciones).catch(() => setUbicaciones([]))
  }, [])

  if (!ubicaciones) return <Cargando />

  return (
    <>
      <h1 className="h4 d-flex align-items-center gap-2 mb-4">
        <span className="icono-rosa"><i className="bi bi-map"></i></span> Mapa de ubicaciones del complejo
      </h1>
      <div className="row g-3">
        {ubicaciones.map((u) => (
          <div className="col-md-6" key={u.id}>
            <div className="tarjeta p-3 h-100">
              <div className="d-flex gap-2 pb-3 border-bottom">
                <i className="bi bi-geo-alt text-body-secondary"></i>
                <div>
                  <h2 className="h6 mb-0">{u.nombre}</h2>
                  <span className="etiqueta-chica">{u.direccion}</span>
                </div>
              </div>
              <p className="small text-body-secondary mt-3 mb-0">{u.descripcion}</p>
            </div>
          </div>
        ))}
      </div>
    </>
  )
}

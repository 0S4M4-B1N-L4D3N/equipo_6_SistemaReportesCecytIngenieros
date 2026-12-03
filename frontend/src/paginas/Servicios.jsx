// =====================================================================
//  Servicios (/servicios)
//  Lista de servicios activos con búsqueda en vivo (GET /api/servicios/?q=texto).
//
//  CÓMO FUNCIONA LA BÚSQUEDA
//  La búsqueda la hace Django (filtra por nombre). Para no mandar una petición por
//  cada tecla, se espera 250 ms después de la última tecla ("debounce"):
//    - cada cambio de "busqueda" programa una petición con setTimeout
//    - si se escribe otra letra antes de 250 ms, la función de limpieza (return)
//      cancela la anterior con clearTimeout
// =====================================================================
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Cargando } from '../componentes/Comunes'

export default function Servicios() {
  const { usuario } = useAuth()
  const [servicios, setServicios] = useState([])
  const [busqueda, setBusqueda] = useState('')
  const [cargando, setCargando] = useState(true)

  // Cada vez que cambia el texto, se le pide a Django la lista filtrada (?q=texto)
  useEffect(() => {
    const espera = setTimeout(() => {
      // encodeURIComponent: convierte espacios y acentos para que viajen bien en la dirección
      api('/servicios/?q=' + encodeURIComponent(busqueda))
        .then(setServicios).catch(() => {}).finally(() => setCargando(false))
    }, 250)
    // Función de limpieza: React la ejecuta antes de repetir el efecto
    return () => clearTimeout(espera)
  }, [busqueda])        // [busqueda]: el efecto se repite cada vez que cambia el texto

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <h1 className="h4 m-0">Servicios disponibles</h1>
        <div className="input-group" style={{ maxWidth: '20rem' }}>
          <span className="input-group-text bg-white"><i className="bi bi-search"></i></span>
          <input className="form-control" placeholder="Buscar servicio…" value={busqueda}
                 onChange={(e) => setBusqueda(e.target.value)} />
        </div>
      </div>

      {cargando ? <Cargando /> : (
        <div className="row g-3">
          {servicios.map((s) => (
            <div className="col-md-6" key={s.id}>
              <div className="tarjeta p-3 h-100 d-flex gap-3">
                <span className="icono-rosa grande"><i className="bi bi-gear"></i></span>
                <div>
                  <h2 className="h6 mb-1">{s.nombre} <span className="estado estado-resuelto ms-1">Disponible</span></h2>
                  <p className="etiqueta-chica mb-2">{s.descripcion}</p>
                  {/* El tutor no puede reportar, así que no ve el botón */}
                  {usuario.rol !== 'tutor' && (
                    <Link to="/reportes" className="btn btn-linea btn-sm">Reportar un problema</Link>
                  )}
                </div>
              </div>
            </div>
          ))}
          {servicios.length === 0 && <p className="text-body-secondary">No se encontró ningún servicio.</p>}
        </div>
      )}
    </>
  )
}

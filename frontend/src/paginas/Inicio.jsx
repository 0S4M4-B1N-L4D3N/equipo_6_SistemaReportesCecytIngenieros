// =====================================================================
//  Página de inicio (/)
//  Bienvenida pública. El botón lleva al panel si hay sesión o al login si no.
// =====================================================================
import { Link } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'

export default function Inicio() {
  const { usuario } = useAuth()       // null si no ha iniciado sesión
  return (
    <section className="hero">
      <p className="fw-bold mb-2">CECYTOS WEB REPORTES E INCIDENCIAS</p>
      <h1 className="mb-4">Bienvenido estimado usuario</h1>
      {/* El destino del botón depende de si hay sesión */}
      <Link className="btn btn-rosa px-4" to={usuario ? '/panel' : '/login'}>
        inicio <i className="bi bi-arrow-right"></i>
      </Link>
    </section>
  )
}

// =====================================================================
//  Plantilla general del sitio
//  Barra de arriba (nombre del sitio, menú según si hay sesión, rol del usuario
//  y botón de salir). <Outlet /> es donde se dibuja la página de la ruta actual.
// =====================================================================
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'

export default function LayoutPrincipal() {
  const { usuario, logout } = useAuth()
  const navigate = useNavigate()

  async function cerrarSesion() {
    await logout()
    navigate('/')
  }

  return (
    <>
      {/* ======================= BARRA SUPERIOR ======================= */}
      <nav className="navbar navbar-expand-md topbar py-0">
        <div className="container-xl">
          <NavLink className="marca" to="/"><i className="bi bi-mortarboard-fill"></i> CECYTOS WEB REPORTES E INCIDENCIAS</NavLink>
          <button className="navbar-toggler my-2" type="button" data-bs-toggle="collapse" data-bs-target="#menuNav"
                  aria-controls="menuNav" aria-expanded="false" aria-label="Mostrar menú">
            <span className="navbar-toggler-icon"></span>
          </button>
          <div className="collapse navbar-collapse" id="menuNav">
            <ul className="navbar-nav ms-auto align-items-md-center">
              <li className="nav-item"><NavLink className="nav-link" to="/" end>Inicio</NavLink></li>
              {usuario ? (
                <>
                  <li className="nav-item"><NavLink className="nav-link" to="/panel">Mi panel</NavLink></li>
                  {usuario.es_admin && (
                    <li className="nav-item"><NavLink className="nav-link" to="/administracion">Administración</NavLink></li>
                  )}
                  <li className="nav-item">
                    <button type="button" className="nav-link" onClick={cerrarSesion}>Cerrar sesión</button>
                  </li>
                  {usuario.rol && (
                    <li className="nav-item ms-md-2">
                      <span className={`rol rol-${usuario.rol}`}>{usuario.rol_display}</span>
                    </li>
                  )}
                </>
              ) : (
                <>
                  <li className="nav-item"><NavLink className="nav-link" to="/login">Iniciar sesión</NavLink></li>
                  <li className="nav-item"><NavLink className="nav-link" to="/registro">Registrarse</NavLink></li>
                </>
              )}
            </ul>
          </div>
        </div>
      </nav>

      <main className="container-xl py-4">
        <Outlet />
      </main>
    </>
  )
}

// =====================================================================
//  Plantilla general del sitio
//  Barra de arriba (nombre del sitio, menú según si hay sesión, rol del usuario
//  y botón de salir). <Outlet /> es donde se dibuja la página de la ruta actual.
//
//  CÓMO FUNCIONA
//  App.jsx pone casi todas las páginas "dentro" de este componente. La barra se
//  dibuja una sola vez y solo cambia lo que está en <Outlet />.
//  El menú cambia solo cuando cambia "usuario" (viene de AuthContext).
// =====================================================================
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'

export default function LayoutPrincipal() {
  const { usuario, logout } = useAuth()
  const navigate = useNavigate()          // función para cambiar de página desde el código

  async function cerrarSesion() {
    await logout()                        // borra el token en Django y en el navegador
    navigate('/')                         // regresa al inicio
  }

  return (
    // <> </> es un "fragmento": agrupa varios elementos sin agregar un <div> extra
    <>
      {/* ======================= BARRA SUPERIOR ======================= */}
      {/* navbar-expand-md: en pantallas medianas o más grandes el menú se ve completo;
          en celular se esconde detrás del botón de las tres rayas */}
      <nav className="navbar navbar-expand-md topbar py-0">
        <div className="container-xl">
          {/* NavLink es como <a>, pero cambia de página sin recargar y marca la página activa */}
          <NavLink className="marca" to="/"><i className="bi bi-mortarboard-fill"></i> CECYTOS WEB REPORTES E INCIDENCIAS</NavLink>
          {/* Botón de celular: el JavaScript de Bootstrap abre/cierra el elemento con id="menuNav" */}
          <button className="navbar-toggler my-2" type="button" data-bs-toggle="collapse" data-bs-target="#menuNav"
                  aria-controls="menuNav" aria-expanded="false" aria-label="Mostrar menú">
            <span className="navbar-toggler-icon"></span>
          </button>
          <div className="collapse navbar-collapse" id="menuNav">
            <ul className="navbar-nav ms-auto align-items-md-center">
              {/* end: solo se marca activo en "/" exacto (si no, siempre estaría activo) */}
              <li className="nav-item"><NavLink className="nav-link" to="/" end>Inicio</NavLink></li>
              {/* condición ? (si hay sesión) : (si no hay sesión) */}
              {usuario ? (
                <>
                  <li className="nav-item"><NavLink className="nav-link" to="/panel">Mi panel</NavLink></li>
                  {/* condición && elemento: el enlace solo aparece si es administrador */}
                  {usuario.es_admin && (
                    <li className="nav-item"><NavLink className="nav-link" to="/administracion">Administración</NavLink></li>
                  )}
                  <li className="nav-item">
                    <button type="button" className="nav-link" onClick={cerrarSesion}>Cerrar sesión</button>
                  </li>
                  {/* Etiqueta de color con el tipo de cuenta (clases .rol-alumno, .rol-docente... en estilos.css) */}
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

      {/* Aquí se dibuja la página de la ruta actual (Panel, Reportes, Login...) */}
      <main className="container-xl py-4">
        <Outlet />
      </main>
    </>
  )
}

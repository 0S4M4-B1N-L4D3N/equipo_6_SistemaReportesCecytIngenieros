// =====================================================================
//  Plantilla del panel de administración
//  Menú lateral con las secciones de /administracion. Solo llegan aquí
//  administradores (lo revisa RutaAdmin en RutasProtegidas.jsx).
//
//  CÓMO FUNCIONA
//  Igual que LayoutPrincipal: el menú se queda fijo y la sección elegida se
//  dibuja en <Outlet />. NavLink agrega la clase "active" al enlace de la página
//  actual, y estilos.css lo resalta.
// =====================================================================
import { NavLink, Outlet } from 'react-router-dom'

export default function LayoutAdmin() {
  return (
    <div className="admin-layout">
      {/* ======================= MENÚ LATERAL ======================= */}
      {/* bi-... son iconos de Bootstrap Icons. "end" en Estadísticas: solo activo en /administracion exacto */}
      <aside className="sidebar">
        <div className="titulo-seccion">ADMINISTRACIÓN</div>
        <NavLink to="/administracion" end><i className="bi bi-clock-history"></i> Estadísticas</NavLink>
        <NavLink to="/administracion/usuarios"><i className="bi bi-people"></i> Usuarios</NavLink>
        <NavLink to="/administracion/servicios"><i className="bi bi-clipboard"></i> Servicios</NavLink>
        <NavLink to="/administracion/problemas"><i className="bi bi-exclamation-triangle"></i> Problemas</NavLink>
        <NavLink to="/administracion/ubicaciones"><i className="bi bi-geo-alt"></i> Ubicaciones</NavLink>
        <NavLink to="/administracion/sugerencias"><i className="bi bi-lightbulb"></i> Sugerencias</NavLink>
        <NavLink to="/administracion/conducta"><i className="bi bi-clipboard-check"></i> Conducta</NavLink>
        <div className="volver">
          <NavLink to="/panel"><i className="bi bi-arrow-return-left"></i> Volver al portal</NavLink>
        </div>
      </aside>

      {/* Contenido de la sección elegida (Usuarios, Servicios, Problemas...) */}
      <section className="admin-contenido">
        <Outlet />
      </section>
    </div>
  )
}

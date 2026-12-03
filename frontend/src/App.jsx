// =====================================================================
//  Rutas del sitio (qué pantalla se ve en cada dirección)
// =====================================================================
import { Link, Route, Routes } from 'react-router-dom'

import LayoutPrincipal from './componentes/LayoutPrincipal'
import LayoutAdmin from './componentes/LayoutAdmin'
import { RutaAdmin, RutaPrivada } from './componentes/RutasProtegidas'

import Inicio from './paginas/Inicio'
import Login from './paginas/Login'
import Registro from './paginas/Registro'
import Panel from './paginas/Panel'
import Reportes from './paginas/Reportes'
import Sugerencias from './paginas/Sugerencias'
import Perfil from './paginas/Perfil'
import Servicios from './paginas/Servicios'
import Ubicaciones from './paginas/Ubicaciones'
import Conducta from './paginas/Conducta'

import Estadisticas from './paginas/admin/Estadisticas'
import Usuarios from './paginas/admin/Usuarios'
import ServiciosAdmin from './paginas/admin/ServiciosAdmin'
import Problemas from './paginas/admin/Problemas'
import UbicacionesAdmin from './paginas/admin/UbicacionesAdmin'
import SugerenciasAdmin from './paginas/admin/SugerenciasAdmin'

export default function App() {
  return (
    <Routes>
      {/* Páginas con la barra superior */}
      <Route element={<LayoutPrincipal />}>
        <Route path="/" element={<Inicio />} />
        <Route path="/login" element={<Login />} />
        <Route path="/registro" element={<Registro />} />

        {/* Solo con sesión iniciada */}
        <Route element={<RutaPrivada />}>
          <Route path="/panel" element={<Panel />} />
          <Route path="/reportes" element={<Reportes />} />
          <Route path="/sugerencias" element={<Sugerencias />} />
          <Route path="/perfil" element={<Perfil />} />
          <Route path="/servicios" element={<Servicios />} />
          <Route path="/ubicaciones" element={<Ubicaciones />} />
          <Route path="/conducta" element={<Conducta />} />
        </Route>

        <Route path="*" element={<NoEncontrada />} />
      </Route>

      {/* Administración: solo administradores (rol admin o superusuario), con menú lateral */}
      <Route path="/administracion" element={<RutaAdmin />}>
        <Route element={<LayoutAdmin />}>
          <Route index element={<Estadisticas />} />
          <Route path="usuarios" element={<Usuarios />} />
          <Route path="servicios" element={<ServiciosAdmin />} />
          <Route path="problemas" element={<Problemas />} />
          <Route path="ubicaciones" element={<UbicacionesAdmin />} />
          <Route path="sugerencias" element={<SugerenciasAdmin />} />
          <Route path="conducta" element={<Conducta />} />
        </Route>
      </Route>
    </Routes>
  )
}

function NoEncontrada() {
  return (
    <div className="text-center py-5">
      <h1 className="h3">Página no encontrada</h1>
      <Link to="/" className="btn btn-oscuro mt-3">Volver al inicio</Link>
    </div>
  )
}

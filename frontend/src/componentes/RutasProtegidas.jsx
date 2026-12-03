// =====================================================================
//  Rutas protegidas
//  RutaPrivada: pide haber iniciado sesión.  RutaAdmin: pide ser administrador.
//  Ojo: esto solo oculta pantallas; la seguridad real la pone la API de Django.
// =====================================================================
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'

// Si no hay sesión, manda al login (y recuerda a qué página quería entrar)
export function RutaPrivada() {
  const { usuario } = useAuth()
  const ubicacion = useLocation()
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />
  return <Outlet />
}

// Solo administradores (rol admin o superusuario). Un alumno que escriba /administracion regresa a su panel.
export function RutaAdmin() {
  const { usuario } = useAuth()
  const ubicacion = useLocation()
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />
  if (!usuario.es_admin) return <Navigate to="/panel" replace />
  return <Outlet />
}

// =====================================================================
//  Rutas protegidas
//  RutaPrivada: pide haber iniciado sesión.  RutaAdmin: pide ser administrador.
//  Ojo: esto solo oculta pantallas; la seguridad real la pone la API de Django.
//
//  CÓMO FUNCIONA
//  Son componentes "guardia" que se ponen en App.jsx alrededor de otras rutas.
//  Si el usuario puede pasar, devuelven <Outlet /> (se dibuja la página pedida);
//  si no, devuelven <Navigate> (que cambia de página automáticamente).
// =====================================================================
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'

// Si no hay sesión, manda al login (y recuerda a qué página quería entrar)
export function RutaPrivada() {
  const { usuario } = useAuth()
  const ubicacion = useLocation()
  // replace: no deja la página protegida en el historial (el botón "atrás" no regresa a ella)
  // state.desde: Login.jsx lo lee para regresar aquí después de iniciar sesión
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />
  return <Outlet />
}

// Solo administradores (rol admin o superusuario). Un alumno que escriba /administracion regresa a su panel.
export function RutaAdmin() {
  const { usuario } = useAuth()
  const ubicacion = useLocation()
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />
  // es_admin viene de Django (PerfilSerializer): true para rol admin o superusuario
  if (!usuario.es_admin) return <Navigate to="/panel" replace />
  return <Outlet />
}

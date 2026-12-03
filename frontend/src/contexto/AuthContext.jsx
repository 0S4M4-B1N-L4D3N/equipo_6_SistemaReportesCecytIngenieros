// =====================================================================
//  Sesión del usuario: guarda el token y los datos del usuario
//  y los comparte con todas las pantallas.
// =====================================================================
import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../api'

const AuthContext = createContext(null)

function leerUsuarioGuardado() {
  try {
    return JSON.parse(localStorage.getItem('usuario'))
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(leerUsuarioGuardado)

  // Al abrir el sitio se piden de nuevo los datos del usuario (por si el admin le cambió el rol)
  useEffect(() => {
    if (localStorage.getItem('token')) {
      api('/auth/perfil/').then(guardarUsuario).catch(() => {})
    }
  }, [])

  async function login(correo, contrasena) {
    const datos = await api('/auth/login/', { method: 'POST', datos: { correo, contrasena } })
    localStorage.setItem('token', datos.token)
    guardarUsuario(datos.usuario)
    return datos.usuario
  }

  async function logout() {
    try {
      await api('/auth/logout/', { method: 'POST' })     // Django borra el token
    } catch {
      // si el servidor no responde, igual se cierra la sesión en el navegador
    }
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')
    setUsuario(null)
  }

  function guardarUsuario(datos) {
    localStorage.setItem('usuario', JSON.stringify(datos))
    setUsuario(datos)
  }

  return (
    <AuthContext.Provider value={{ usuario, login, logout, guardarUsuario }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}

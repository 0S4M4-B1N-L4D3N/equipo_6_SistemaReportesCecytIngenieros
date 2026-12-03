// =====================================================================
//  Sesión del usuario: guarda el token y los datos del usuario
//  y los comparte con todas las pantallas.
//
//  CÓMO FUNCIONA
//  Un "Context" de React es una forma de compartir datos con todos los componentes
//  sin pasarlos uno por uno. main.jsx envuelve la app con <AuthProvider>, y cualquier
//  página puede hacer:
//      const { usuario, login, logout } = useAuth()
//  Cuando "usuario" cambia (al entrar o salir), React vuelve a dibujar todas las
//  pantallas que lo usan: por ejemplo, la barra de arriba cambia su menú sola.
//
//  Qué se guarda en localStorage (memoria del navegador que sobrevive al recargar):
//    'token'   -> el token que dio Django al iniciar sesión
//    'usuario' -> los datos del usuario en texto JSON (para no esperar a la API al recargar)
// =====================================================================
import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../api'

const AuthContext = createContext(null)

// Lee el usuario guardado. try/catch por si el texto guardado está dañado (JSON inválido).
function leerUsuarioGuardado() {
  try {
    return JSON.parse(localStorage.getItem('usuario'))
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  // useState(función): el valor inicial se calcula una sola vez, al abrir el sitio
  const [usuario, setUsuario] = useState(leerUsuarioGuardado)

  // Al abrir el sitio se piden de nuevo los datos del usuario (por si el admin le cambió el rol)
  // useEffect con [] al final: se ejecuta UNA vez, después del primer dibujo
  useEffect(() => {
    if (localStorage.getItem('token')) {
      api('/auth/perfil/').then(guardarUsuario).catch(() => {})
    }
  }, [])

  // Lo usa la página de Login. Si la contraseña está mal, api() lanza un error
  // y Login lo atrapa para mostrar el mensaje.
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
    setUsuario(null)                                     // todas las pantallas ven "sin sesión"
  }

  // Guarda el usuario en localStorage y en el estado (también lo usa Perfil.jsx al editar)
  function guardarUsuario(datos) {
    localStorage.setItem('usuario', JSON.stringify(datos))
    setUsuario(datos)
  }

  // value = lo que reciben los componentes al llamar useAuth()
  return (
    <AuthContext.Provider value={{ usuario, login, logout, guardarUsuario }}>
      {children}
    </AuthContext.Provider>
  )
}

// Atajo para leer el contexto: const { usuario } = useAuth()
export function useAuth() {
  return useContext(AuthContext)
}

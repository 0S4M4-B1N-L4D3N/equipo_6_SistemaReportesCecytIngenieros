// =====================================================================
//  Iniciar sesión (/login)
//  Manda correo y contraseña con login() de AuthContext (POST /api/auth/login/).
//  Al entrar regresa a la página que se quería abrir, o al panel.
//
//  CÓMO FUNCIONA UN FORMULARIO EN REACT (el mismo patrón se usa en todas las páginas)
//  1. Cada input guarda su valor en un estado: const [correo, setCorreo] = useState('')
//  2. value={correo} muestra el estado; onChange lo actualiza con cada tecla
//     (se llama "input controlado": React siempre sabe qué hay escrito).
//  3. Al enviar, onSubmit llama a enviar(), que hace la petición a la API.
//  4. try / catch / finally:
//       try     -> lo que debe pasar si todo sale bien
//       catch   -> si la API responde error, se muestra el mensaje
//       finally -> se ejecuta siempre (aquí: volver a habilitar el botón)
// =====================================================================
import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexto/AuthContext'
import { mensajeDeError } from '../api'
import { Alerta } from '../componentes/Comunes'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const ubicacion = useLocation()
  const [correo, setCorreo] = useState('')
  const [contrasena, setContrasena] = useState('')
  const [error, setError] = useState(null)          // texto del error a mostrar, o null
  const [enviando, setEnviando] = useState(false)   // true mientras espera a Django (desactiva el botón)

  // Mensaje que manda la pantalla de registro ("Cuenta creada...")
  // ?. (encadenamiento opcional): si state no existe, da undefined en lugar de un error
  const mensaje = ubicacion.state?.mensaje

  async function enviar(e) {
    e.preventDefault()          // evita que el navegador recargue la página (comportamiento normal de un form)
    setEnviando(true)
    setError(null)
    try {
      await login(correo, contrasena)       // AuthContext: pide el token y guarda el usuario
      // Regresa a la página que se quería abrir (la guardó RutaPrivada) o al panel
      navigate(ubicacion.state?.desde || '/panel', { replace: true })
    } catch (err) {
      setError(mensajeDeError(err))
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="row justify-content-center py-md-5">
      <div className="col-sm-9 col-md-6 col-lg-4">
        <h1 className="h3 mb-4">Iniciar sesión</h1>
        {/* Alerta verde (éxito) o roja (danger) de Bootstrap */}
        {mensaje && !error && <Alerta alerta={{ tipo: 'success', texto: mensaje }} />}
        {error && <Alerta alerta={{ tipo: 'danger', texto: error }} />}
        <form onSubmit={enviar}>
          <div className="mb-3">
            <label className="form-label" htmlFor="correo">Correo electrónico</label>
            {/* required: el navegador no deja enviar el formulario vacío */}
            <input id="correo" className="form-control" placeholder="nombre@ejemplo.com" required
                   value={correo} onChange={(e) => setCorreo(e.target.value)} />
          </div>
          <div className="mb-3">
            <label className="form-label" htmlFor="contrasena">Contraseña</label>
            <input id="contrasena" type="password" className="form-control" required
                   value={contrasena} onChange={(e) => setContrasena(e.target.value)} />
          </div>
          <button type="submit" className="btn btn-oscuro w-100" disabled={enviando}>
            {enviando ? 'Entrando...' : 'Iniciar sesión'}
          </button>
        </form>
        <p className="text-center small mt-3">¿No tienes cuenta? <Link to="/registro">Registrarse</Link></p>
      </div>
    </div>
  )
}

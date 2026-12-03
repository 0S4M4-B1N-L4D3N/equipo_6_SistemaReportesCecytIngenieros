// =====================================================================
//  Iniciar sesión (/login)
//  Manda correo y contraseña con login() de AuthContext (POST /api/auth/login/).
//  Al entrar regresa a la página que se quería abrir, o al panel.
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
  const [error, setError] = useState(null)
  const [enviando, setEnviando] = useState(false)

  // Mensaje que manda la pantalla de registro ("Cuenta creada...")
  const mensaje = ubicacion.state?.mensaje

  async function enviar(e) {
    e.preventDefault()
    setEnviando(true)
    setError(null)
    try {
      await login(correo, contrasena)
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
        {mensaje && !error && <Alerta alerta={{ tipo: 'success', texto: mensaje }} />}
        {error && <Alerta alerta={{ tipo: 'danger', texto: error }} />}
        <form onSubmit={enviar}>
          <div className="mb-3">
            <label className="form-label" htmlFor="correo">Correo electrónico</label>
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

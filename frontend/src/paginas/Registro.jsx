// =====================================================================
//  Crear cuenta (/registro)
//  POST /api/auth/registro/. Las cuentas nuevas siempre son de alumno.
//  Número de control y CURP son opcionales; los errores de Django se muestran bajo cada campo.
// =====================================================================
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, mensajeDeError } from '../api'
import { Alerta, Campo } from '../componentes/Comunes'

export default function Registro() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ nombre_completo: '', email: '', contrasena: '', numero_control: '', curp: '' })
  const [errores, setErrores] = useState({})
  const [error, setError] = useState(null)

  function cambiar(e) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function enviar(e) {
    e.preventDefault()
    setError(null)
    try {
      const respuesta = await api('/auth/registro/', { method: 'POST', datos: form })
      navigate('/login', { state: { mensaje: respuesta.detail } })
    } catch (err) {
      setErrores(err.datos || {})
      setError(mensajeDeError(err))
    }
  }

  const clase = (campo) => 'form-control' + (errores[campo] ? ' is-invalid' : '')

  return (
    <div className="row justify-content-center py-md-5">
      <div className="col-sm-9 col-md-6 col-lg-4">
        <h1 className="h3 mb-4">Registro de cuenta</h1>
        {error && <Alerta alerta={{ tipo: 'danger', texto: error }} />}
        <form onSubmit={enviar} noValidate>
          <Campo etiqueta="Nombre completo" id="nombre_completo" errores={errores.nombre_completo}>
            <input id="nombre_completo" name="nombre_completo" className={clase('nombre_completo')}
                   placeholder="Nombre(s) y apellidos" value={form.nombre_completo} onChange={cambiar} />
          </Campo>
          <Campo etiqueta="Correo electrónico" id="email" errores={errores.email}>
            <input id="email" name="email" type="email" className={clase('email')} placeholder="nombre@ejemplo.com"
                   value={form.email} onChange={cambiar} />
          </Campo>
          <Campo etiqueta="Contraseña (mínimo 8 caracteres)" id="contrasena" errores={errores.contrasena}>
            <input id="contrasena" name="contrasena" type="password" className={clase('contrasena')}
                   value={form.contrasena} onChange={cambiar} />
          </Campo>
          <Campo etiqueta="Número de control (opcional)" id="numero_control" errores={errores.numero_control}>
            <input id="numero_control" name="numero_control" className={clase('numero_control')}
                   value={form.numero_control} onChange={cambiar} />
          </Campo>
          <Campo etiqueta="CURP (opcional)" id="curp" errores={errores.curp}>
            <input id="curp" name="curp" className={clase('curp') + ' text-uppercase'} maxLength={18}
                   value={form.curp} onChange={cambiar} />
          </Campo>
          <button type="submit" className="btn btn-oscuro w-100">Registrarme</button>
        </form>
        <p className="text-center small mt-3">¿Ya tienes cuenta? <Link to="/login">Iniciar sesión</Link></p>
      </div>
    </div>
  )
}

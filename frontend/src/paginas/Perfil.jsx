// =====================================================================
//  Mi perfil (/perfil)
//  GET y PATCH /api/auth/perfil/: nombre completo, número de control, CURP y C.C.T.
//  El tutor ve sus datos pero no los puede cambiar.
//
//  CÓMO FUNCIONA
//  1. El formulario empieza lleno con los datos del usuario que ya están en AuthContext
//     (no hace falta pedirlos a la API: llegaron al iniciar sesión).
//  2. Al guardar se manda PATCH con los 4 campos. Django los limpia (mayúsculas) y valida.
//  3. Django responde con el usuario actualizado y guardarUsuario() lo pone en AuthContext,
//     así la barra de arriba y el panel muestran el nombre nuevo sin recargar.
// =====================================================================
import { useState } from 'react'
import { api, mensajeDeError } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Alerta, Campo } from '../componentes/Comunes'

export default function Perfil() {
  const { usuario, guardarUsuario } = useAuth()
  const tutor = usuario.rol === 'tutor'       // las cuentas de tutor son de solo lectura
  const [form, setForm] = useState({
    // || '': si el dato es null, el input recibe '' (React no quiere value={null})
    nombre_completo: usuario.nombre_completo || usuario.nombre || '',
    numero_control: usuario.numero_control || '',
    curp: usuario.curp || '',
    cct: usuario.cct || '',
  })
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  function cambiar(e) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function guardar(e) {
    e.preventDefault()
    try {
      const datos = await api('/auth/perfil/', { method: 'PATCH', datos: form })
      guardarUsuario(datos)        // actualiza el usuario en todo el sitio
      setErrores({})               // quita los bordes rojos de un intento anterior
      setAlerta({ tipo: 'success', texto: 'Perfil actualizado.' })
    } catch (err) {
      setErrores(err.datos || {})
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  const clase = (campo) => 'form-control' + (errores[campo] ? ' is-invalid' : '')

  return (
    <div className="row justify-content-center">
      <div className="col-md-8 col-lg-6">
        {/* onCerrar: la X de la alerta la quita poniendo el estado en null */}
        <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />
        <div className="tarjeta p-4">
          <h1 className="h4 mb-4"><i className="bi bi-person-vcard"></i> Mi perfil</h1>
          <form onSubmit={guardar} noValidate>
            <Campo etiqueta="Nombre completo" id="nombre_completo" errores={errores.nombre_completo}>
              <input id="nombre_completo" name="nombre_completo" className={clase('nombre_completo')}
                     value={form.nombre_completo} onChange={cambiar} disabled={tutor} />
              {/* disabled={tutor}: para el tutor los campos se ven pero no se pueden editar */}
            </Campo>
            <div className="row g-3">
              <div className="col-sm-6">
                <Campo etiqueta="Número de control" id="numero_control" errores={errores.numero_control}>
                  <input id="numero_control" name="numero_control" className={clase('numero_control')}
                         value={form.numero_control} onChange={cambiar} disabled={tutor} />
                </Campo>
              </div>
              <div className="col-sm-6">
                <Campo etiqueta="C.C.T. (Clave de Centro de Trabajo)" id="cct" errores={errores.cct}>
                  <input id="cct" name="cct" className={clase('cct') + ' text-uppercase'} maxLength={10}
                         placeholder="15ECT0001K" value={form.cct} onChange={cambiar} disabled={tutor} />
                </Campo>
              </div>
            </div>
            <Campo etiqueta="CURP" id="curp" errores={errores.curp}>
              <input id="curp" name="curp" className={clase('curp') + ' text-uppercase'} maxLength={18}
                     value={form.curp} onChange={cambiar} disabled={tutor} />
            </Campo>
            {/* Correo y tipo de cuenta solo se muestran: no están en el formulario que se manda */}
            <div className="mb-3">
              <label className="form-label" htmlFor="correo">Correo</label>
              <input id="correo" className="form-control" value={usuario.email || usuario.username} disabled />
              <small className="text-body-secondary"><i className="bi bi-lock"></i> No modificable</small>
            </div>
            <div className="mb-3">
              <label className="form-label">Tipo de cuenta</label>
              <div><span className={`rol rol-${usuario.rol}`}>{usuario.rol_display}</span></div>
            </div>
            {tutor ? (
              <p className="small text-body-secondary mb-0"><i className="bi bi-eye"></i> Cuenta de solo lectura.</p>
            ) : (
              <button type="submit" className="btn btn-oscuro w-100">Guardar cambios</button>
            )}
          </form>
        </div>
      </div>
    </div>
  )
}

// =====================================================================
//  Administración · Usuarios
//  Crear cuentas con tipo y datos escolares (POST /api/usuarios/), cambiar el rol
//  (PATCH /api/usuarios/<id>/rol/) y borrar cuentas (los administradores no se borran).
//
//  CÓMO FUNCIONA
//  - La tabla viene de GET /api/usuarios/ (solo admin).
//  - "Nuevo usuario" abre un formulario; al crear, Django valida todo (correo repetido,
//    contraseña corta, CURP...) y devuelve la cuenta nueva, que se agrega a la tabla.
//  - El tipo de cuenta se cambia con el <select> de cada fila: el PATCH se manda al instante.
//  - Las reglas (no cambiarte a ti mismo, no tocar superusuarios, no borrar admins) las
//    aplica Django; aquí solo se esconden los controles para que no se intente.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../../api'
import { useAuth } from '../../contexto/AuthContext'
import { Alerta, Campo, Cargando } from '../../componentes/Comunes'

// Opciones del tipo de cuenta (los valores son los de Perfil.ROLES en cuentas1/models.py)
const ROLES = [
  { valor: 'alumno', texto: 'Alumno' },
  { valor: 'docente', texto: 'Docente' },
  { valor: 'tutor', texto: 'Tutor' },
  { valor: 'admin', texto: 'Administrador' },
]
const VACIO = { nombre_completo: '', email: '', contrasena: '', rol: 'alumno', numero_control: '', curp: '', cct: '' }

export default function Usuarios() {
  // usuario: yo -> se renombra para no confundir "el admin que está usando la página" con los de la tabla
  const { usuario: yo } = useAuth()
  const [usuarios, setUsuarios] = useState(null)
  const [form, setForm] = useState(null)          // null = formulario cerrado
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/usuarios/').then(setUsuarios)
  }, [])

  async function crear(e) {
    e.preventDefault()
    try {
      const nuevo = await api('/usuarios/', { method: 'POST', datos: form })
      setUsuarios([...usuarios, nuevo])         // va al final (la lista está ordenada por fecha de registro)
      setForm(null)
      setAlerta({ tipo: 'success', texto: `Cuenta de ${nuevo.rol_display.toLowerCase()} creada para ${nuevo.nombre}.` })
    } catch (err) {
      setErrores(err.datos || {})
    }
  }

  async function cambiarRol(u, rol) {
    try {
      const actualizado = await api(`/usuarios/${u.id}/rol/`, { method: 'PATCH', datos: { rol } })
      // Reemplaza solo la fila del usuario cambiado (así cambia también el color del select)
      setUsuarios(usuarios.map((x) => (x.id === u.id ? actualizado : x)))
      setAlerta({ tipo: 'success', texto: `${u.nombre || u.username} ahora es ${actualizado.rol_display.toLowerCase()}.` })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  async function eliminar(u) {
    if (!window.confirm(`¿Eliminar a ${u.nombre || u.username}? También se borrarán sus reportes y sugerencias.`)) return
    try {
      await api(`/usuarios/${u.id}/`, { method: 'DELETE' })
      setUsuarios(usuarios.filter((x) => x.id !== u.id))
      setAlerta({ tipo: 'success', texto: 'Usuario eliminado.' })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  if (!usuarios) return <Cargando />

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1 className="h4 m-0">Gestión de usuarios activos</h1>
        {/* Abre el formulario vacío y limpia errores de un intento anterior */}
        <button type="button" className="btn btn-oscuro btn-sm" onClick={() => { setForm({ ...VACIO }); setErrores({}) }}>
          <i className="bi bi-person-plus"></i> Nuevo usuario
        </button>
      </div>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />

      {/* ------------ Crear una cuenta con su tipo ------------ */}
      {form && (
        <div className="tarjeta p-4 mb-4" style={{ maxWidth: '40rem' }}>
          <h2 className="h6 mb-3">Nuevo usuario</h2>
          <form onSubmit={crear} noValidate>
            <Campo etiqueta="Nombre completo" id="nombre_completo" errores={errores.nombre_completo}>
              <input id="nombre_completo" className={'form-control' + (errores.nombre_completo ? ' is-invalid' : '')}
                     value={form.nombre_completo} onChange={(e) => setForm({ ...form, nombre_completo: e.target.value })} />
            </Campo>
            <Campo etiqueta="Correo electrónico" id="email" errores={errores.email}>
              <input id="email" type="email" className={'form-control' + (errores.email ? ' is-invalid' : '')}
                     value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </Campo>
            <Campo etiqueta="Contraseña (mínimo 8 caracteres)" id="contrasena" errores={errores.contrasena}>
              <input id="contrasena" type="password" className={'form-control' + (errores.contrasena ? ' is-invalid' : '')}
                     value={form.contrasena} onChange={(e) => setForm({ ...form, contrasena: e.target.value })} />
            </Campo>
            <Campo etiqueta="Tipo de cuenta" id="rol" errores={errores.rol}>
              <select id="rol" className="form-select" value={form.rol} onChange={(e) => setForm({ ...form, rol: e.target.value })}>
                {ROLES.map((r) => <option key={r.valor} value={r.valor}>{r.texto}</option>)}
              </select>
            </Campo>
            <div className="row g-3">
              <div className="col-sm-4">
                <Campo etiqueta="Número de control" id="numero_control" errores={errores.numero_control}>
                  <input id="numero_control" className={'form-control' + (errores.numero_control ? ' is-invalid' : '')}
                         value={form.numero_control} onChange={(e) => setForm({ ...form, numero_control: e.target.value })} />
                </Campo>
              </div>
              <div className="col-sm-8">
                <Campo etiqueta="CURP" id="curp" errores={errores.curp}>
                  <input id="curp" maxLength={18} className={'form-control text-uppercase' + (errores.curp ? ' is-invalid' : '')}
                         value={form.curp} onChange={(e) => setForm({ ...form, curp: e.target.value })} />
                </Campo>
              </div>
            </div>
            <Campo etiqueta="C.C.T. (opcional)" id="cct" errores={errores.cct}>
              <input id="cct" maxLength={10} placeholder="15ECT0001K" className={'form-control text-uppercase' + (errores.cct ? ' is-invalid' : '')}
                     value={form.cct} onChange={(e) => setForm({ ...form, cct: e.target.value })} />
            </Campo>
            <button type="submit" className="btn btn-oscuro">Crear cuenta</button>{' '}
            <button type="button" className="btn btn-linea" onClick={() => setForm(null)}>Cancelar</button>
          </form>
        </div>
      )}

      <div className="tarjeta">
        <table className="table tabla">
          <thead><tr><th>Nombre</th><th>Correo</th><th>No. de control</th><th>Tipo de cuenta</th><th>Fecha registro</th><th>Acciones</th></tr></thead>
          <tbody>
            {/* Aquí map usa llaves { } porque antes del return se calcula "fijo" */}
            {usuarios.map((u) => {
              // Un superusuario de Django y tu propia cuenta no cambian de tipo
              const fijo = u.es_superusuario || u.id === yo.id
              return (
                <tr key={u.id}>
                  <td className="fw-semibold">{u.nombre || u.username}</td>
                  <td>{u.email}</td>
                  <td>{u.numero_control || '—'}</td>
                  <td>
                    {fijo ? (
                      <span className={`rol rol-${u.rol}`}>{u.rol_display}</span>
                    ) : (
                      <select className={`form-select form-select-sm select-rol rol-${u.rol}`} value={u.rol}
                              onChange={(e) => cambiarRol(u, e.target.value)} aria-label={`Tipo de cuenta de ${u.nombre}`}>
                        {ROLES.map((r) => <option key={r.valor} value={r.valor}>{r.texto}</option>)}
                      </select>
                    )}
                  </td>
                  <td>{formatearFecha(u.date_joined)}</td>
                  <td>
                    {/* Los administradores no se pueden borrar: en lugar del botón se ve "Protegido" */}
                    {u.rol === 'admin' ? (
                      <span className="estado estado-protegido"><i className="bi bi-lock"></i> Protegido</span>
                    ) : (
                      <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(u)}>
                        <i className="bi bi-trash"></i>
                      </button>
                    )}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </>
  )
}

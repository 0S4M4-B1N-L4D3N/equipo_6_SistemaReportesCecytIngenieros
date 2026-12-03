// =====================================================================
//  Administración · Servicios
//  Crear, editar, activar/desactivar y borrar servicios (/api/servicios/).
//
//  CÓMO FUNCIONA (el mismo patrón usa UbicacionesAdmin.jsx)
//  Un solo formulario sirve para crear y para editar. El estado "form" dice qué hacer:
//    form = null          -> formulario cerrado
//    form = { sin id }    -> nuevo:  POST  /api/servicios/
//    form = { id: 3, ...} -> editar: PATCH /api/servicios/3/
//  Después de guardar, la tabla se actualiza con la respuesta de Django sin volver a pedir la lista.
//  Como el usuario es admin, Django también devuelve los servicios inactivos.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, mensajeDeError } from '../../api'
import { Alerta, Campo, Cargando } from '../../componentes/Comunes'

const VACIO = { nombre: '', descripcion: '', activo: true }

export default function ServiciosAdmin() {
  const [servicios, setServicios] = useState(null)
  const [form, setForm] = useState(null)        // null = formulario cerrado; con id = editar; sin id = nuevo
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/servicios/').then(setServicios)
  }, [])

  // Abre el formulario: con un servicio para editarlo, o con null para uno nuevo.
  // { ...servicio } hace una COPIA, así lo que se escribe no cambia la tabla hasta guardar.
  function abrir(servicio) {
    setForm(servicio ? { ...servicio } : { ...VACIO })
    setErrores({})
  }

  async function guardar(e) {
    e.preventDefault()
    try {
      if (form.id) {
        const editado = await api(`/servicios/${form.id}/`, { method: 'PATCH', datos: form })
        setServicios(servicios.map((s) => (s.id === editado.id ? editado : s)))
        setAlerta({ tipo: 'success', texto: 'Servicio actualizado.' })
      } else {
        const nuevo = await api('/servicios/', { method: 'POST', datos: form })
        setServicios([...servicios, nuevo])        // el nuevo va al final (la lista está ordenada por id)
        setAlerta({ tipo: 'success', texto: 'Servicio creado.' })
      }
      setForm(null)                                // cierra el formulario
    } catch (err) {
      setErrores(err.datos || {})
    }
  }

  async function eliminar(s) {
    if (!window.confirm(`¿Eliminar el servicio "${s.nombre}"? Sus reportes se conservan sin servicio.`)) return
    try {
      await api(`/servicios/${s.id}/`, { method: 'DELETE' })
      setServicios(servicios.filter((x) => x.id !== s.id))
      setAlerta({ tipo: 'success', texto: 'Servicio eliminado.' })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  if (!servicios) return <Cargando />

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1 className="h4 m-0">Catálogo operativo de servicios</h1>
        <button type="button" className="btn btn-oscuro btn-sm" onClick={() => abrir(null)}>
          <i className="bi bi-plus-lg"></i> Nuevo servicio
        </button>
      </div>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />

      {/* ------------ Formulario (nuevo o editar) ------------ */}
      {form && (
        <div className="tarjeta p-4 mb-4" style={{ maxWidth: '40rem' }}>
          <h2 className="h6 mb-3">{form.id ? 'Editar servicio' : 'Nuevo servicio'}</h2>
          <form onSubmit={guardar} noValidate>
            <Campo etiqueta="Nombre" id="nombre" errores={errores.nombre}>
              <input id="nombre" className={'form-control' + (errores.nombre ? ' is-invalid' : '')}
                     value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
            </Campo>
            <Campo etiqueta="Descripción" id="descripcion" errores={errores.descripcion}>
              <textarea id="descripcion" rows={3} className="form-control"
                        value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })}></textarea>
            </Campo>
            <div className="form-check mb-3">
              {/* En un checkbox el valor está en e.target.checked (true/false), no en value */}
              <input id="activo" type="checkbox" className="form-check-input"
                     checked={form.activo} onChange={(e) => setForm({ ...form, activo: e.target.checked })} />
              <label className="form-check-label" htmlFor="activo">Activo (visible para los alumnos)</label>
            </div>
            <button type="submit" className="btn btn-oscuro">Guardar</button>{' '}
            <button type="button" className="btn btn-linea" onClick={() => setForm(null)}>Cancelar</button>
          </form>
        </div>
      )}

      <div className="tarjeta">
        <table className="table tabla">
          <thead><tr><th>ID</th><th>Nombre</th><th>Descripción</th><th>Estado</th><th>Acciones</th></tr></thead>
          <tbody>
            {servicios.map((s) => (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td className="fw-semibold">{s.nombre}</td>
                {/* Descripciones largas se cortan a 60 caracteres para que la tabla no crezca */}
                <td className="small">{s.descripcion.length > 60 ? s.descripcion.slice(0, 60) + '…' : s.descripcion}</td>
                <td>
                  {s.activo
                    ? <span className="estado estado-resuelto">Activo</span>
                    : <span className="estado estado-protegido">Inactivo</span>}
                </td>
                <td className="acciones">
                  <button type="button" className="btn-icono" title="Editar" onClick={() => abrir(s)}>
                    <i className="bi bi-pencil-square"></i>
                  </button>
                  <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(s)}>
                    <i className="bi bi-trash"></i>
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}

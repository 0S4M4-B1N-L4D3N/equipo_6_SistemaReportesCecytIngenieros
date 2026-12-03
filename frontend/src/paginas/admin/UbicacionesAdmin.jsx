// =====================================================================
//  Administración · Ubicaciones
//  Crear, editar y borrar ubicaciones (/api/ubicaciones/).
//
//  CÓMO FUNCIONA
//  Igual que ServiciosAdmin.jsx: un formulario para crear (POST) y editar (PATCH),
//  según si "form" tiene id o no. La tabla se actualiza con la respuesta de Django.
//  Si se borra una ubicación, los reportes que la usaban se quedan sin ubicación (SET_NULL).
// =====================================================================
import { useEffect, useState } from 'react'
import { api, mensajeDeError } from '../../api'
import { Alerta, Campo, Cargando } from '../../componentes/Comunes'

const VACIO = { nombre: '', direccion: '', descripcion: '' }

export default function UbicacionesAdmin() {
  const [ubicaciones, setUbicaciones] = useState(null)
  const [form, setForm] = useState(null)        // null = formulario cerrado; con id = editar; sin id = nueva
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/ubicaciones/').then(setUbicaciones)
  }, [])

  // Abre el formulario con una COPIA de la ubicación (editar) o vacío (nueva)
  function abrir(ubicacion) {
    setForm(ubicacion ? { ...ubicacion } : { ...VACIO })
    setErrores({})
  }

  async function guardar(e) {
    e.preventDefault()
    try {
      if (form.id) {
        const editada = await api(`/ubicaciones/${form.id}/`, { method: 'PATCH', datos: form })
        // Reemplaza solo la fila editada
        setUbicaciones(ubicaciones.map((u) => (u.id === editada.id ? editada : u)))
        setAlerta({ tipo: 'success', texto: 'Ubicación actualizada.' })
      } else {
        const nueva = await api('/ubicaciones/', { method: 'POST', datos: form })
        setUbicaciones([...ubicaciones, nueva])
        setAlerta({ tipo: 'success', texto: 'Ubicación creada.' })
      }
      setForm(null)
    } catch (err) {
      setErrores(err.datos || {})
    }
  }

  async function eliminar(u) {
    if (!window.confirm(`¿Eliminar la ubicación "${u.nombre}"?`)) return
    try {
      await api(`/ubicaciones/${u.id}/`, { method: 'DELETE' })
      setUbicaciones(ubicaciones.filter((x) => x.id !== u.id))
      setAlerta({ tipo: 'success', texto: 'Ubicación eliminada.' })
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  if (!ubicaciones) return <Cargando />

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1 className="h4 m-0">Gestión de infraestructura y mapas</h1>
        <button type="button" className="btn btn-oscuro btn-sm" onClick={() => abrir(null)}>
          <i className="bi bi-plus-lg"></i> Nueva ubicación
        </button>
      </div>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />

      {form && (
        <div className="tarjeta p-4 mb-4" style={{ maxWidth: '40rem' }}>
          <h2 className="h6 mb-3">{form.id ? 'Editar ubicación' : 'Nueva ubicación'}</h2>
          <form onSubmit={guardar} noValidate>
            <Campo etiqueta="Nombre" id="nombre" errores={errores.nombre}>
              <input id="nombre" className={'form-control' + (errores.nombre ? ' is-invalid' : '')}
                     value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} />
            </Campo>
            <Campo etiqueta="Dirección" id="direccion" errores={errores.direccion}>
              <input id="direccion" className={'form-control' + (errores.direccion ? ' is-invalid' : '')}
                     value={form.direccion} onChange={(e) => setForm({ ...form, direccion: e.target.value })} />
            </Campo>
            <Campo etiqueta="Descripción" id="descripcion" errores={errores.descripcion}>
              <textarea id="descripcion" rows={3} className="form-control"
                        value={form.descripcion} onChange={(e) => setForm({ ...form, descripcion: e.target.value })}></textarea>
            </Campo>
            <button type="submit" className="btn btn-oscuro">Guardar</button>{' '}
            <button type="button" className="btn btn-linea" onClick={() => setForm(null)}>Cancelar</button>
          </form>
        </div>
      )}

      <div className="tarjeta">
        <table className="table tabla">
          <thead><tr><th>Nombre</th><th>Dirección</th><th>Descripción</th><th>Acciones</th></tr></thead>
          <tbody>
            {ubicaciones.map((u) => (
              <tr key={u.id}>
                <td className="fw-semibold">{u.nombre}</td>
                <td>{u.direccion}</td>
                <td className="small">{u.descripcion.length > 50 ? u.descripcion.slice(0, 50) + '…' : u.descripcion}</td>
                <td className="acciones">
                  <button type="button" className="btn-icono" title="Editar" onClick={() => abrir(u)}>
                    <i className="bi bi-geo-alt"></i>
                  </button>
                  <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(u)}>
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

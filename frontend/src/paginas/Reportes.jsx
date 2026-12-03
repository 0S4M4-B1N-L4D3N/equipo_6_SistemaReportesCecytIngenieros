// =====================================================================
//  Reportes de problemas (/reportes)
//  Formulario para reportar un problema (servicio + ubicación) y lista de reportes.
//  API: /api/incidencias/, /api/servicios/, /api/ubicaciones/. El tutor solo ve la lista de todos.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Alerta, Campo, Cargando, Estado } from '../componentes/Comunes'

const FORM_VACIO = { titulo: '', servicio: '', descripcion: '', ubicacion: '' }

export default function Reportes() {
  const { usuario } = useAuth()
  const tutor = usuario.rol === 'tutor'       // solo lectura: sin formulario, ve los reportes de todos
  const [servicios, setServicios] = useState([])
  const [ubicaciones, setUbicaciones] = useState([])
  const [historial, setHistorial] = useState([])
  const [cargando, setCargando] = useState(true)
  const [form, setForm] = useState(FORM_VACIO)
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  // Al abrir la pantalla se piden las listas y el historial a Django
  useEffect(() => {
    Promise.all([api('/servicios/'), api('/ubicaciones/'), api('/incidencias/')])
      .then(([s, u, h]) => { setServicios(s); setUbicaciones(u); setHistorial(h) })
      .catch((err) => setAlerta({ tipo: 'danger', texto: mensajeDeError(err) }))
      .finally(() => setCargando(false))
  }, [])

  function cambiar(e) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function enviar(e) {
    e.preventDefault()
    setAlerta(null)
    try {
      const nuevo = await api('/incidencias/', {
        method: 'POST',
        datos: { ...form, servicio: form.servicio || null, ubicacion: form.ubicacion || null },
      })
      setHistorial([nuevo, ...historial])          // aparece arriba sin recargar la página
      setForm(FORM_VACIO)
      setErrores({})
      setAlerta({ tipo: 'success', texto: 'Tu reporte se envió correctamente.' })
    } catch (err) {
      setErrores(err.datos || {})
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  const clase = (campo, base = 'form-control') => base + (errores[campo] ? ' is-invalid' : '')

  return (
    <>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />
      <div className="row g-4">
        {/* ------------ Formulario (el tutor no lo ve) ------------ */}
        {!tutor && <div className="col-lg-5">
          <div className="tarjeta p-4">
            <h2 className="h5 mb-3">Reportar un problema</h2>
            <form onSubmit={enviar} noValidate>
              <Campo etiqueta="Problema" id="titulo" errores={errores.titulo}>
                <input id="titulo" name="titulo" className={clase('titulo')} maxLength={150}
                       value={form.titulo} onChange={cambiar} />
              </Campo>
              <Campo etiqueta="Servicio relacionado" id="servicio" errores={errores.servicio}>
                <select id="servicio" name="servicio" className={clase('servicio', 'form-select')}
                        value={form.servicio} onChange={cambiar}>
                  <option value="">Selecciona un servicio</option>
                  {servicios.map((s) => <option key={s.id} value={s.id}>{s.nombre}</option>)}
                </select>
              </Campo>
              <Campo etiqueta="Descripción del problema" id="descripcion" errores={errores.descripcion}>
                <textarea id="descripcion" name="descripcion" rows={4} className={clase('descripcion')}
                          value={form.descripcion} onChange={cambiar}></textarea>
              </Campo>
              <Campo etiqueta="Ubicación" id="ubicacion" errores={errores.ubicacion}>
                <select id="ubicacion" name="ubicacion" className={clase('ubicacion', 'form-select')}
                        value={form.ubicacion} onChange={cambiar}>
                  <option value="">Selecciona una ubicación</option>
                  {ubicaciones.map((u) => <option key={u.id} value={u.id}>{u.nombre}</option>)}
                </select>
              </Campo>
              <button type="submit" className="btn btn-oscuro w-100">Enviar reporte</button>
            </form>
          </div>
        </div>}

        {/* ------------ Historial ------------ */}
        <div className={tutor ? 'col-12' : 'col-lg-7'}>
          <h2 className="h5 mb-3">{tutor ? 'Reportes de los alumnos' : 'Historial de mis incidencias'}</h2>
          <div className="tarjeta">
            {cargando ? <Cargando /> : (
              <table className="table tabla">
                <thead>
                  <tr>{tutor && <th>Alumno</th>}<th>Título</th><th>Servicio</th>{tutor && <th>Ubicación</th>}<th>Estado</th><th>Fecha</th></tr>
                </thead>
                <tbody>
                  {historial.map((inc) => (
                    <tr key={inc.id} title={inc.descripcion}>
                      {tutor && <td>{inc.usuario_nombre}</td>}
                      <td className="fw-semibold">{inc.titulo}</td>
                      <td>{inc.servicio_nombre || '—'}</td>
                      {tutor && <td>{inc.ubicacion_nombre || '—'}</td>}
                      <td><Estado valor={inc.estado} texto={inc.estado_display} /></td>
                      <td>{formatearFecha(inc.fecha)}</td>
                    </tr>
                  ))}
                  {historial.length === 0 && (
                    <tr><td colSpan={6} className="text-center text-body-secondary">
                      {tutor ? 'Todavía no hay reportes.' : 'Aún no has reportado ningún problema.'}
                    </td></tr>
                  )}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </>
  )
}

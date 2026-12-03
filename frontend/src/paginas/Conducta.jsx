// =====================================================================
//  Reportes de conducta: los docentes reportan el comportamiento de sus alumnos
//  - docente: hace reportes y ve (y puede borrar) los suyos
//  - alumno: ve los reportes que le hicieron
//  - tutor: ve todos, sin modificar
//  - administrador: ve todos, puede hacer reportes y borrar
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Alerta, Campo, Cargando } from '../componentes/Comunes'

const GRAVEDADES = [
  { valor: 'leve', texto: 'Leve' },
  { valor: 'moderada', texto: 'Moderada' },
  { valor: 'grave', texto: 'Grave' },
]
const VACIO = { alumno: '', asunto: '', gravedad: 'leve', descripcion: '' }

export default function Conducta() {
  const { usuario } = useAuth()
  const puedeReportar = usuario.rol === 'docente' || usuario.es_admin
  const esAlumno = usuario.rol === 'alumno'

  const [reportes, setReportes] = useState(null)
  const [alumnos, setAlumnos] = useState([])
  const [form, setForm] = useState(VACIO)
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/conducta/').then(setReportes).catch((err) => setAlerta({ tipo: 'danger', texto: mensajeDeError(err) }))
    if (puedeReportar) api('/alumnos/').then(setAlumnos).catch(() => {})
  }, [puedeReportar])

  function cambiar(e) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function enviar(e) {
    e.preventDefault()
    try {
      const nuevo = await api('/conducta/', { method: 'POST', datos: { ...form, alumno: form.alumno || null } })
      setReportes([nuevo, ...reportes])
      setForm(VACIO)
      setErrores({})
      setAlerta({ tipo: 'success', texto: `Reporte enviado a ${nuevo.alumno_nombre}.` })
    } catch (err) {
      setErrores(err.datos || {})
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  async function eliminar(r) {
    if (!window.confirm(`¿Eliminar el reporte "${r.asunto}" de ${r.alumno_nombre}?`)) return
    try {
      await api(`/conducta/${r.id}/`, { method: 'DELETE' })
      setReportes(reportes.filter((x) => x.id !== r.id))
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  const titulo = esAlumno ? 'Reportes sobre mi comportamiento'
    : usuario.rol === 'docente' ? 'Reportes que he hecho' : 'Todos los reportes de conducta'
  const clase = (campo, base = 'form-control') => base + (errores[campo] ? ' is-invalid' : '')

  return (
    <>
      <h1 className="h4 d-flex align-items-center gap-2 mb-4">
        <span className="icono-rosa"><i className="bi bi-clipboard-check"></i></span> Reportes de conducta
      </h1>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />

      <div className="row g-4">
        {/* ------------ Formulario: solo docentes y administradores ------------ */}
        {puedeReportar && (
          <div className="col-lg-5">
            <div className="tarjeta p-4">
              <h2 className="h5 mb-3">Nuevo reporte</h2>
              <form onSubmit={enviar} noValidate>
                <Campo etiqueta="Alumno" id="alumno" errores={errores.alumno}>
                  <select id="alumno" name="alumno" className={clase('alumno', 'form-select')} value={form.alumno} onChange={cambiar}>
                    <option value="">Selecciona un alumno</option>
                    {alumnos.map((a) => (
                      <option key={a.id} value={a.id}>{a.nombre}{a.numero_control ? ` — ${a.numero_control}` : ''}</option>
                    ))}
                  </select>
                </Campo>
                <Campo etiqueta="Asunto" id="asunto" errores={errores.asunto}>
                  <input id="asunto" name="asunto" className={clase('asunto')} maxLength={150}
                         placeholder="Ej. Uso del celular en clase" value={form.asunto} onChange={cambiar} />
                </Campo>
                <Campo etiqueta="Gravedad" id="gravedad" errores={errores.gravedad}>
                  <select id="gravedad" name="gravedad" className="form-select" value={form.gravedad} onChange={cambiar}>
                    {GRAVEDADES.map((g) => <option key={g.valor} value={g.valor}>{g.texto}</option>)}
                  </select>
                </Campo>
                <Campo etiqueta="Descripción" id="descripcion" errores={errores.descripcion}>
                  <textarea id="descripcion" name="descripcion" rows={4} className={clase('descripcion')}
                            placeholder="¿Qué pasó, cuándo y dónde?" value={form.descripcion} onChange={cambiar}></textarea>
                </Campo>
                <button type="submit" className="btn btn-oscuro w-100">Enviar reporte</button>
              </form>
            </div>
          </div>
        )}

        {/* ------------ Lista ------------ */}
        <div className={puedeReportar ? 'col-lg-7' : 'col-12'}>
          <h2 className="h5 mb-3">{titulo}</h2>
          <div className="tarjeta">
            {!reportes ? <Cargando /> : (
              <table className="table tabla">
                <thead>
                  <tr>
                    {!esAlumno && <th>Alumno</th>}
                    {usuario.rol !== 'docente' && <th>Docente</th>}
                    <th>Asunto</th><th>Gravedad</th><th>Fecha</th>
                    {puedeReportar && <th></th>}
                  </tr>
                </thead>
                <tbody>
                  {reportes.map((r) => (
                    <tr key={r.id}>
                      {!esAlumno && <td>{r.alumno_nombre}</td>}
                      {usuario.rol !== 'docente' && <td>{r.docente_nombre}</td>}
                      <td>
                        <div className="fw-semibold">{r.asunto}</div>
                        <div className="small text-body-secondary">{r.descripcion}</div>
                      </td>
                      <td><span className={`gravedad gravedad-${r.gravedad}`}>{r.gravedad_display}</span></td>
                      <td>{formatearFecha(r.fecha)}</td>
                      {puedeReportar && (
                        <td>
                          <button type="button" className="btn-icono peligro" title="Eliminar" onClick={() => eliminar(r)}>
                            <i className="bi bi-trash"></i>
                          </button>
                        </td>
                      )}
                    </tr>
                  ))}
                  {reportes.length === 0 && (
                    <tr><td colSpan={6} className="text-center text-body-secondary">
                      {esAlumno ? 'No tienes reportes de conducta.' : 'Todavía no hay reportes de conducta.'}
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

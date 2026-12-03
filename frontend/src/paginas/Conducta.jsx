// =====================================================================
//  Reportes de conducta: los docentes reportan el comportamiento de sus alumnos
//  - docente: hace reportes y ve (y puede borrar) los suyos
//  - alumno: ve los reportes que le hicieron
//  - tutor: ve todos, sin modificar
//  - administrador: ve todos, puede hacer reportes y borrar
//
//  CÓMO FUNCIONA
//  La misma página sirve para los 4 roles. Django decide QUÉ reportes devuelve
//  GET /api/conducta/ (los hechos, los recibidos o todos); aquí solo se decide
//  qué se muestra: formulario, columnas de la tabla y botón de borrar.
//  1. Al abrir pide los reportes y, si puede reportar, la lista de alumnos (/api/alumnos/).
//  2. Al enviar, Django pone como docente al usuario que inició sesión y revisa que
//     el elegido sea alumno. El reporte nuevo se agrega arriba de la tabla.
//  3. Al borrar, pide confirmación, llama DELETE y lo quita de la lista.
// =====================================================================
import { useEffect, useState } from 'react'
import { api, formatearFecha, mensajeDeError } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Alerta, Campo, Cargando } from '../componentes/Comunes'

// Opciones del select de gravedad (los valores son los mismos que GRAVEDADES en portal/models.py)
const GRAVEDADES = [
  { valor: 'leve', texto: 'Leve' },
  { valor: 'moderada', texto: 'Moderada' },
  { valor: 'grave', texto: 'Grave' },
]
// Formulario limpio: la gravedad empieza en "leve" (igual que el valor por defecto en Django)
const VACIO = { alumno: '', asunto: '', gravedad: 'leve', descripcion: '' }

export default function Conducta() {
  const { usuario } = useAuth()
  // Banderas que deciden qué se muestra (Django vuelve a revisar los permisos de todos modos)
  const puedeReportar = usuario.rol === 'docente' || usuario.es_admin
  const esAlumno = usuario.rol === 'alumno'

  const [reportes, setReportes] = useState(null)     // null = cargando; después, la lista
  const [alumnos, setAlumnos] = useState([])
  const [form, setForm] = useState(VACIO)
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  useEffect(() => {
    api('/conducta/').then(setReportes).catch((err) => setAlerta({ tipo: 'danger', texto: mensajeDeError(err) }))
    // Solo docentes y admin piden la lista de alumnos (a los demás Django les respondería 403)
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
    // window.confirm abre el cuadro "Aceptar / Cancelar" del navegador; si cancela, no se hace nada
    if (!window.confirm(`¿Eliminar el reporte "${r.asunto}" de ${r.alumno_nombre}?`)) return
    try {
      await api(`/conducta/${r.id}/`, { method: 'DELETE' })
      // filter deja todos los reportes menos el borrado
      setReportes(reportes.filter((x) => x.id !== r.id))
    } catch (err) {
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  // Título de la lista según el rol (dos condiciones seguidas: si alumno... si no, si docente... si no...)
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
                      // Muestra "Nombre — número de control" para distinguir alumnos con el mismo nombre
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
                    {/* El alumno no necesita la columna Alumno (siempre es él) y el docente no necesita
                        la columna Docente (siempre es él). Tutor y admin ven las dos. */}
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
                      {/* Clase gravedad-leve / -moderada / -grave: color en estilos.css */}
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

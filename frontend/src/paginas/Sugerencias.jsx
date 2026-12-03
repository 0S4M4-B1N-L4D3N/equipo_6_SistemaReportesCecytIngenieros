// =====================================================================
//  Sugerencias (/sugerencias)
//  Formulario para proponer una mejora y lista de propuestas (/api/sugerencias/).
//  El tutor no tiene formulario y ve las de todos.
//
//  CÓMO FUNCIONA
//  Igual que Reportes.jsx pero más sencillo: un solo GET al abrir y un POST al enviar.
//  Django decide qué sugerencias devuelve (las propias, o todas para tutor y admin).
//  Aquí cada input actualiza su campo directamente en onChange (sin función cambiar()).
// =====================================================================
import { useEffect, useState } from 'react'
import { api, mensajeDeError } from '../api'
import { useAuth } from '../contexto/AuthContext'
import { Alerta, Campo, Cargando } from '../componentes/Comunes'

export default function Sugerencias() {
  const { usuario } = useAuth()
  const tutor = usuario.rol === 'tutor'       // solo lectura: sin formulario, ve las ideas de todos
  const [ideas, setIdeas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [form, setForm] = useState({ titulo: '', propuesta: '' })
  const [errores, setErrores] = useState({})
  const [alerta, setAlerta] = useState(null)

  // Al abrir: pide la lista. Si falla, muestra el error; en cualquier caso quita el "Cargando"
  useEffect(() => {
    api('/sugerencias/').then(setIdeas)
      .catch((err) => setAlerta({ tipo: 'danger', texto: mensajeDeError(err) }))
      .finally(() => setCargando(false))
  }, [])

  async function enviar(e) {
    e.preventDefault()
    try {
      const nueva = await api('/sugerencias/', { method: 'POST', datos: form })
      setIdeas([nueva, ...ideas])          // la nueva va primero: [nueva, ...las que ya había]
      setForm({ titulo: '', propuesta: '' })
      setErrores({})
      setAlerta({ tipo: 'success', texto: '¡Gracias! Tu sugerencia se publicó.' })
    } catch (err) {
      setErrores(err.datos || {})
      setAlerta({ tipo: 'danger', texto: mensajeDeError(err) })
    }
  }

  return (
    <>
      <Alerta alerta={alerta} onCerrar={() => setAlerta(null)} />
      <div className="row g-4">
        {/* ------------ Formulario (el tutor no lo ve) ------------ */}
        {!tutor && <div className="col-lg-5">
          <div className="tarjeta p-4">
            <h2 className="h5 mb-3">Aportar idea sustentable</h2>
            <form onSubmit={enviar} noValidate>
              <Campo etiqueta="Título de la propuesta" id="titulo" errores={errores.titulo}>
                <input id="titulo" className={'form-control' + (errores.titulo ? ' is-invalid' : '')} maxLength={150}
                       value={form.titulo} onChange={(e) => setForm({ ...form, titulo: e.target.value })} />
              </Campo>
              <Campo etiqueta="Propuesta / desarrollo" id="propuesta" errores={errores.propuesta}>
                <textarea id="propuesta" rows={5} className={'form-control' + (errores.propuesta ? ' is-invalid' : '')}
                          value={form.propuesta} onChange={(e) => setForm({ ...form, propuesta: e.target.value })}></textarea>
              </Campo>
              <button type="submit" className="btn btn-oscuro w-100">Publicar sugerencia</button>
            </form>
          </div>
        </div>}
        {/* ------------ Lista de sugerencias ------------ */}
        <div className={tutor ? 'col-12' : 'col-lg-7'}>
          <h2 className="h5 mb-3">{tutor ? 'Sugerencias de los alumnos' : 'Mis ideas enviadas'}</h2>
          {cargando && <Cargando />}
          {ideas.map((idea) => (
            <div key={idea.id} className="border-bottom py-3">
              <h3 className="h6 mb-1">{idea.titulo}</h3>
              <p className="small text-body-secondary mb-1">{idea.propuesta}</p>
              <small className="text-body-secondary">
                {/* El tutor ve quién la escribió */}
                {tutor && <><i className="bi bi-person-circle"></i> {idea.usuario_nombre} · </>}
                {new Date(idea.fecha).toLocaleDateString('es-MX')}
              </small>
            </div>
          ))}
          {!cargando && ideas.length === 0 && (
            <p className="text-body-secondary">{tutor ? 'Todavía no hay sugerencias.' : 'Todavía no has enviado ideas.'}</p>
          )}
        </div>
      </div>
    </>
  )
}

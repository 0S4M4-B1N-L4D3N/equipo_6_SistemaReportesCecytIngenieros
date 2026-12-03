// =====================================================================
//  Administración · Estadísticas (/administracion)
//  Totales de GET /api/estadisticas/, incluidos los usuarios por tipo de cuenta.
//
//  CÓMO FUNCIONA
//  Django manda un objeto con los totales, por ejemplo { usuarios: 4, servicios: 4, ... }.
//  METRICAS dice qué tarjeta y qué barra dibujar para cada clave, así no se repite
//  el mismo HTML seis veces: se recorre la lista con .map().
// =====================================================================
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api'
import { Cargando } from '../../componentes/Comunes'

// clave = nombre del dato en la respuesta de Django; color = color de Bootstrap para la barra
const METRICAS = [
  { clave: 'usuarios', nombre: 'Total de usuarios', color: 'primary' },
  { clave: 'servicios', nombre: 'Total servicios', color: 'success' },
  { clave: 'incidencias', nombre: 'Total incidencias', color: 'warning' },
  { clave: 'ubicaciones', nombre: 'Total ubicaciones campus', color: 'info' },
  { clave: 'sugerencias', nombre: 'Total sugerencias emitidas', color: 'danger' },
  { clave: 'conducta', nombre: 'Total reportes de conducta', color: 'secondary' },
]

// Para las etiquetas de "usuarios por tipo de cuenta" (datos.por_rol)
const ROLES = [
  { valor: 'alumno', texto: 'Alumnos' },
  { valor: 'docente', texto: 'Docentes' },
  { valor: 'tutor', texto: 'Tutores' },
  { valor: 'admin', texto: 'Administradores' },
]

export default function Estadisticas() {
  const [datos, setDatos] = useState(null)

  useEffect(() => {
    api('/estadisticas/').then(setDatos)
  }, [])

  if (!datos) return <Cargando />

  // reduce suma todos los totales: 0 + usuarios + servicios + ...
  const total = METRICAS.reduce((suma, m) => suma + datos[m.clave], 0)
  // Porcentaje de cada métrica sobre el total (si el total es 0 se evita dividir entre 0)
  const porcentaje = (valor) => (total ? Math.round((valor / total) * 100) : 0)

  return (
    <>
      <h1 className="h4 mb-4">Métricas del sistema</h1>

      <div className="row g-3 mb-4">
        {METRICAS.map((m) => (
          <div className="col" key={m.clave}>
            <div className="tarjeta p-3 h-100">
              <div className="etiqueta-chica">{m.nombre}</div>
              <div className="h3 fw-bold mb-0">{datos[m.clave]}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Usuarios por tipo de cuenta */}
      <div className="tarjeta p-3 mb-4 d-flex flex-wrap gap-3 align-items-center">
        <span className="etiqueta-chica">Usuarios por tipo de cuenta:</span>
        {ROLES.map((r) => (
          // ?? 0: si ese rol no viene en la respuesta, muestra 0
          <span key={r.valor} className={`rol rol-${r.valor}`}>{r.texto}: {datos.por_rol?.[r.valor] ?? 0}</span>
        ))}
      </div>

      <div className="tarjeta p-4 mb-4">
        <h2 className="h6 mb-3">Distribución de registros ({total} en total)</h2>
        {METRICAS.map((m) => (
          <div key={m.clave}>
            <div className="d-flex justify-content-between small">
              <span>{m.nombre}</span>
              <span>{datos[m.clave]} ({porcentaje(datos[m.clave])} %)</span>
            </div>
            {/* Barra de progreso de Bootstrap: el ancho es el porcentaje */}
            <div className="progress mb-3" style={{ height: '.6rem' }}>
              <div className={`progress-bar bg-${m.color}`} style={{ width: `${porcentaje(datos[m.clave])}%` }}></div>
            </div>
          </div>
        ))}
      </div>

      <Link to="/" className="banner-bienvenida">BIENVENIDA</Link>
    </>
  )
}

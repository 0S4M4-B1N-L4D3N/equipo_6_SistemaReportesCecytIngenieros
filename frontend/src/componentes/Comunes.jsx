// =====================================================================
//  Componentes pequeños que se repiten en varias pantallas
//  Campo (etiqueta + errores), Alerta, Cargando y Estado (etiqueta de color).
// =====================================================================

// Un campo de formulario con su etiqueta y sus errores
export function Campo({ etiqueta, id, errores, children }) {
  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={id}>{etiqueta}</label>
      {children}
      {errores && <div className="invalid-feedback d-block">{errores.join(' ')}</div>}
    </div>
  )
}

// Mensaje de éxito o error que se puede cerrar
export function Alerta({ alerta, onCerrar }) {
  if (!alerta) return null
  return (
    <div className={`alert alert-${alerta.tipo} alert-dismissible`} role="alert">
      {alerta.texto}
      {onCerrar && <button type="button" className="btn-close" aria-label="Cerrar" onClick={onCerrar}></button>}
    </div>
  )
}

export function Cargando() {
  return (
    <div className="text-center text-body-secondary py-4">
      <div className="spinner-border spinner-border-sm me-2" role="status"></div>Cargando...
    </div>
  )
}

// Etiqueta de color del estado de un reporte
export function Estado({ valor, texto }) {
  return <span className={`estado estado-${valor}`}>{texto}</span>
}

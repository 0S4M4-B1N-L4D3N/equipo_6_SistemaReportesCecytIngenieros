// =====================================================================
//  Componentes pequeños que se repiten en varias pantallas
//  Campo (etiqueta + errores), Alerta, Cargando y Estado (etiqueta de color).
//
//  CÓMO FUNCIONA
//  Cada función es un componente: recibe "props" (los atributos que se le ponen)
//  y devuelve lo que se dibuja. Por ejemplo:
//      <Campo etiqueta="Correo" id="correo" errores={errores.email}>
//        <input id="correo" ... />
//      </Campo>
//  children = lo que va entre la etiqueta de apertura y la de cierre (el <input>).
// =====================================================================

// Un campo de formulario con su etiqueta y sus errores
export function Campo({ etiqueta, id, errores, children }) {
  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={id}>{etiqueta}</label>
      {children}
      {/* errores es la lista que manda Django para este campo, ej. ['Este campo es requerido.'] */}
      {errores && <div className="invalid-feedback d-block">{errores.join(' ')}</div>}
    </div>
  )
}

// Mensaje de éxito o error que se puede cerrar
// alerta = { tipo: 'success' | 'danger' | ..., texto: '...' } o null para no mostrar nada
export function Alerta({ alerta, onCerrar }) {
  if (!alerta) return null          // devolver null = no dibujar nada
  return (
    <div className={`alert alert-${alerta.tipo} alert-dismissible`} role="alert">
      {alerta.texto}
      {onCerrar && <button type="button" className="btn-close" aria-label="Cerrar" onClick={onCerrar}></button>}
    </div>
  )
}

// Se muestra mientras llega la respuesta de la API
export function Cargando() {
  return (
    <div className="text-center text-body-secondary py-4">
      <div className="spinner-border spinner-border-sm me-2" role="status"></div>Cargando...
    </div>
  )
}

// Etiqueta de color del estado de un reporte
// valor = 'pendiente' | 'en_proceso' | 'resuelto' (elige el color en estilos.css); texto = lo que se lee
export function Estado({ valor, texto }) {
  return <span className={`estado estado-${valor}`}>{texto}</span>
}

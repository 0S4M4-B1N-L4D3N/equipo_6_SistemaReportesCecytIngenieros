// =====================================================================
//  Punto de entrada de React
//  Carga Bootstrap, los iconos y los estilos propios, y monta <App /> dentro de
//  BrowserRouter (rutas) y AuthProvider (sesión) en el <div id="root"> de index.html.
// =====================================================================
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'
import './estilos.css'

import App from './App'
import { AuthProvider } from './contexto/AuthContext'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
)

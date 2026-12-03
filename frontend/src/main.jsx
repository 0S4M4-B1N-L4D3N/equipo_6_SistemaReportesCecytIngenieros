// =====================================================================
//  Punto de entrada de React
//  Carga Bootstrap, los iconos y los estilos propios, y monta <App /> dentro de
//  BrowserRouter (rutas) y AuthProvider (sesión) en el <div id="root"> de index.html.
//
//  CÓMO FUNCIONA
//  index.html tiene <script type="module" src="/src/main.jsx">. Vite ejecuta este
//  archivo, que "dibuja" toda la aplicación dentro de <div id="root">.
//  Desde ahí React cambia lo que se ve SIN recargar la página (aplicación de una sola página).
// =====================================================================
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

// Estilos y JavaScript de Bootstrap (el JS hace funcionar el menú desplegable en celular)
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'
// Estilos propios: van DESPUÉS de Bootstrap para poder sobrescribirlo
import './estilos.css'

import App from './App'
import { AuthProvider } from './contexto/AuthContext'

// El orden de los "envoltorios" importa:
//   StrictMode     -> en desarrollo avisa de errores comunes en la consola (no afecta la versión final)
//   BrowserRouter  -> permite usar rutas (/panel, /login...) en cualquier componente
//   AuthProvider   -> comparte la sesión (usuario, login, logout) con todas las páginas
//   App            -> decide qué página mostrar según la dirección
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
)

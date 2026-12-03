import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Configuración de Vite (servidor de desarrollo de React). Docs: https://vite.dev/config/
// "npm run dev" abre el sitio en http://localhost:5173 (ese origen está permitido en CORS de Django)
export default defineConfig({
  plugins: [react()],        // permite escribir JSX y recarga los componentes al guardar sin perder el estado
  server: { port: 5173 },    // puerto de npm run dev
})

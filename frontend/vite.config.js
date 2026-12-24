import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// O navegador chama /api no próprio site e o Vite repassa para a API neste
// computador. Assim o celular do professor, na mesma rede, também funciona.
const proxy = {
  '/api': {
    target: 'http://127.0.0.1:8000',
    rewrite: (path) => path.replace(/^\/api/, '')
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    proxy
  },
  preview: {
    host: true,
    proxy
  }
})

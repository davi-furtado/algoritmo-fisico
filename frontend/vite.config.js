import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// O navegador chama /api no próprio site e o Vite repassa para a API neste
// computador. Assim o celular do professor, na mesma rede, também funciona.
const proxy = {
  '/api': 'http://127.0.0.1:80'
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // npm run build gera frontend/dist, que o main.py e o Docker servem
  server: {
    host: true,
    proxy
  },
  preview: {
    host: true,
    proxy
  }
})

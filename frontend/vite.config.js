import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// O navegador chama /api no próprio site e o Vite repassa para a API neste
// computador. Assim o celular do professor, na mesma rede, também funciona.
const proxy = {
  '/api': 'http://127.0.0.1:8000'
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Pasta servida pelo main.py; vai para o repositório para dispensar o Node
  build: {
    outDir: '../site',
    emptyOutDir: true
  },
  server: {
    host: true,
    proxy
  },
  preview: {
    host: true,
    proxy
  }
})

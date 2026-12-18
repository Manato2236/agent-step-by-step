import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // /api へのリクエストは、手元の Python サーバー（server.py）に渡す
    proxy: { '/api': 'http://localhost:8000' },
  },
})

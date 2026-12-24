import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    proxy: {
      '/search': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/graph': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/nodes': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/edges': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/stats': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/cache': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/reason': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/export': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/import': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/path': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/neighbors': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/clusters': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/suggest': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    }
  }
})

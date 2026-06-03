import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // Strictly required to run Vite inside a Docker container
    port: 5173
  }
})
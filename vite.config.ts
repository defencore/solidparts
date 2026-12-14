import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: './',
  plugins: [react()],
  server: { cors: { origin: 'https://app.solidcraft.io' } },
  build: { chunkSizeWarningLimit: 650 },
})

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { editor } from './tools/editor.mjs'
import { designs } from './tools/generator.mjs'

export default defineConfig({
  base: './',
  plugins: [react(), {
    name:'solidparts-local-designs',
    configureServer(server) { server.middlewares.use(designs).use(editor) },
    configurePreviewServer(server) { server.middlewares.use(designs).use(editor) }
  }],
  server: { cors: { origin: 'https://app.solidcraft.io' } },
  build: { chunkSizeWarningLimit: 650 },
})

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { editor } from './tools/editor.mjs'
import { designs } from './tools/generator.mjs'
import { catalogOrigin } from './tools/site.mjs'

export default defineConfig({
  base: './',
  define: { 'import.meta.env.SOLIDPARTS_ORIGIN': JSON.stringify(catalogOrigin) },
  plugins: [react(), {
    name:'solidparts-local-designs',
    configureServer(server) {
      server.middlewares.use(designs).use(editor).use((req, _res, next) => {
        // Serve the same generated files as preview without copying them to public/.
        if (req.url?.startsWith('/data/')) req.url = '/dist' + req.url
        next()
      })
    },
    configurePreviewServer(server) { server.middlewares.use(designs).use(editor) }
  }],
  server: { cors: { origin: 'https://app.solidcraft.io' } },
  build: { chunkSizeWarningLimit: 650 },
})

// Optional standalone backend. A reverse proxy can serve /api/designs/ on HTTPS.
import { createServer } from 'node:http'
import { designs } from './generator.mjs'

const port = Number(process.env.PORT || 4174)
createServer((req,res) => designs(req,res,() => res.writeHead(404).end()))
  .listen(port,'127.0.0.1', () => console.log('SolidParts designs on http://127.0.0.1:' + port))

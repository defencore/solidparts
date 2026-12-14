import { readFileSync } from 'node:fs'

// The static site, local preview and catalog sync share the Pages domain.
const host = readFileSync(new URL('../public/CNAME', import.meta.url), 'utf8').trim()
if (!/^[a-z0-9-]+(?:\.[a-z0-9-]+)+$/.test(host)) throw new Error('Invalid host in public/CNAME')
export const catalogOrigin = 'https://' + host

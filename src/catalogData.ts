import { filterNames, type Catalog, type Params } from './model'

export function needsLibrary(params: Params) {
  return !!(params.part || params.q || params.view === 'saved' || params.view === 'recent' ||
    filterNames.some(key => params[key]))
}

async function read(name: 'library' | 'cards'): Promise<Catalog> {
  const response = await fetch('./data/' + name + '.json')
  if (!response.ok) throw new Error('Catalog unavailable')
  const data = await response.json()
  if (!Array.isArray(data.items) || !data.items.length || !Array.isArray(data.groups) ||
      !Array.isArray(data.featured) || !!data.cards !== (name === 'cards'))
    throw new Error('Unexpected catalog format')
  return data
}

// Multiple keystrokes and route changes share one request. A failed request
// is never cached, so the user can retry without losing the current URL.
let library: Promise<Catalog> | undefined
export function fullCatalog() {
  return library ??= read('library').catch(error => {
    library = undefined
    throw error
  })
}

export function initialCatalog() {
  const params = Object.fromEntries(new URLSearchParams(location.hash.slice(1)))
  return needsLibrary(params) ? fullCatalog() : read('cards').catch(fullCatalog)
}

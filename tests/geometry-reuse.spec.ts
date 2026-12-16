import { expect, test } from '@playwright/test'
import { href, route, type Catalog, type Result } from '../src/model'

function sharingPair({ items }: Catalog) {
  const first = new Map<string, Result>()
  let fallback: { pack: string, models: Result[] } | undefined
  for (const item of items) for (const variant of item.variants) {
    for (const pack of variant.geometry?.slice(1) ?? []) {
      const previous = first.get(pack)
      if (!previous) first.set(pack, { item, variant })
      else if (previous.variant.preview !== variant.preview) {
        const pair = { pack, models: [previous, { item, variant }] }
        // Prefer two independent parts without large motion studies.
        if (previous.item !== item && !previous.item.operation && !item.operation) return pair
        fallback ??= pair
      }
    }
  }
  if (!fallback) throw new Error('Expected two catalog previews to share a geometry pack')
  return fallback
}

test('switching models reuses geometry while keeping independent SolidCraft downloads', async ({ page, request }) => {
  test.setTimeout(90000)
  const catalog: Catalog = await (await request.get('./data/library.json')).json()
  const { pack, models } = sharingPair(catalog)
  const errors: string[] = [], requests: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('console', message => {
    if (message.type() === 'error') errors.push(message.text())
  })
  // Routing disables the HTTP cache so only the loader can avoid a second fetch.
  await page.route(/\.bin(?:\?|$)/, intercepted => {
    requests.push(intercepted.request().url())
    return intercepted.continue()
  })

  for (const [index, { item, variant }] of models.entries()) {
    const hash = href(route(item, variant))
    if (!index) await page.goto('./' + hash)
    else await page.evaluate(next => { location.hash = next }, hash)
    await expect(page.getByRole('link', { name: 'Download .sc', exact: true })).toHaveAttribute('href', variant.model)
    const canvas = page.locator('.viewer canvas')
    await expect(canvas).toHaveAccessibleName(item.name + ' ' + variant.id, { timeout: 30000 })
    await expect(canvas).toBeVisible({ timeout: 30000 })
    const main = new URL(variant.preview + '?g=' + variant.geometry![0], page.url()).href
    const shared = new URL('data/_geometry/' + pack + '.bin', page.url()).href
    expect(requests).toContain(main)
    expect(requests.filter(url => url === shared), variant.model).toHaveLength(1)
    expect(errors, variant.model).toEqual([])
  }
})

test('large assemblies render with transferred mesh buffers and with workers blocked', async ({page}) => {
  test.setTimeout(90000)
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.addInitScript(() => {
    const NativeWorker = window.Worker
    window.Worker = class extends NativeWorker {
      constructor(url: string | URL, options?: WorkerOptions) {
        if (sessionStorage.getItem('blockWorkers')) {
          document.documentElement.dataset.decoder = 'blocked'
          throw new DOMException('Workers disabled', 'SecurityError')
        }
        super(url,options)
        this.addEventListener('message', ({data}) => {
          if (data?.result?.meshes?.[0]?.index?.length) document.documentElement.dataset.decoder = 'worker'
        })
      }
    }
  })
  await page.goto('./#part=wire-edm-xy')
  const canvas = page.locator('.viewer canvas')
  await expect(canvas).toBeVisible({timeout:30000})
  await expect(page.locator('html')).toHaveAttribute('data-decoder','worker')
  await page.evaluate(() => sessionStorage.setItem('blockWorkers','1'))
  await page.reload()
  await expect(canvas).toBeVisible({timeout:30000})
  await expect(page.locator('html')).toHaveAttribute('data-decoder','blocked')
  await page.getByLabel('Cycle step').selectOption('1')
  await expect(page.getByRole('link',{name:'Download .sc',exact:true})).toHaveAttribute('href','data/wire-edm-xy/model.sc')
  expect(errors).toEqual([])
})

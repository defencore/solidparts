import { expect, test } from '@playwright/test'

test('cards browse, sort and save without fetching full configurations until filters open', async ({page}) => {
  const json: string[] = []
  page.on('request',req => {
    const path = new URL(req.url()).pathname
    if (path.endsWith('.json')) json.push(path.split('/').pop()!)
  })
  await page.goto('./')
  await expect(page.locator('.part').first()).toBeVisible()
  const first = page.locator('.part').first()
  const name = await first.locator('h2').innerText()
  await first.locator('.save').click()
  await page.getByLabel('Sort parts').selectOption('size')
  const top = await first.locator('h2').innerText()
  expect(json).toEqual(['cards.json'])
  await page.getByRole('button',{name:'Filters',exact:true}).click()
  await expect(page.locator('.filters select').first()).toBeVisible({timeout:15000})
  await expect(first.locator('h2')).toHaveText(top)
  await page.getByRole('link',{name:'Saved parts'}).click()
  await expect(first.locator('h2')).toHaveText(name)
  expect(json).toEqual(['cards.json','library.json'])
})

test('direct part links bypass cards, and missing cards fall back to the full library', async ({page}) => {
  let requests = 0
  await page.route('**/data/cards.json',route => { requests++; return route.abort() })
  await page.goto('./#part=socket-head-cap')
  await expect(page.getByRole('link',{name:'Download .sc',exact:true})).toBeVisible()
  expect(requests).toBe(0)
  await page.goto('./?fallback')
  await expect(page.locator('.part').first()).toBeVisible()
  expect(requests).toBe(1)
})

test('Enter before search data arrives opens the latest matching configuration', async ({page}) => {
  let resume!: () => void
  const gate = new Promise<void>(r => resume = r)
  let requests = 0
  await page.route('**/data/library.json',async route => {
    requests++
    await gate
    await route.continue()
  })
  await page.goto('./')
  const field = page.getByRole('searchbox')
  await field.fill('M6')
  await field.fill('ISO 4762 M8x30')
  await field.press('Enter')
  resume()
  await expect(page.getByRole('link',{name:'Download .sc',exact:true})).toHaveAttribute('href','data/socket-head-cap/variants/m8-30.sc',{timeout:15000})
  expect(requests).toBe(1)
})

test('failed full catalog request can be retried while keeping the selected part', async ({page}) => {
  await page.route('**/data/library.json',route=>route.abort(),{times:1})
  await page.goto('./')
  await page.locator('.part a').first().click()
  await page.getByRole('button',{name:'Try again'}).click()
  await expect(page.getByRole('link',{name:'Download .sc',exact:true})).toHaveAttribute('href','data/socket-head-cap/model.sc')
})

test('filter failures replace loading, disappear on close and allow retry', async ({page}) => {
  let requests = 0
  await page.route('**/data/library.json', route => {
    requests++
    return requests < 3 ? route.abort() : route.continue()
  })
  await page.goto('./')
  const filters = page.getByRole('button',{name:'Filters',exact:true})
  const alert = page.getByRole('alert')
  await filters.click()
  await expect(alert).toContainText('Could not load configurations')
  await expect(page.getByText('Loading filters…')).toHaveCount(0)
  await filters.click()
  await expect(alert).toHaveCount(0)
  await filters.click()
  await expect(alert).toBeVisible()
  await alert.getByRole('button',{name:'Try again'}).click()
  await expect(page.locator('.filters select').first()).toBeVisible({timeout:15000})
  await expect(alert).toHaveCount(0)
  await expect(page.getByText('Loading filters…')).toHaveCount(0)
  expect(requests).toBe(3)
})

import { test, expect } from '@playwright/test'
import { href, isDrive, route, type Catalog } from '../src/model'

test('every drive size loads its matching native file and interactive preview', async ({page, request}) => {
  test.setTimeout(360000)
  await page.setViewportSize({width:1024,height:768})
  const catalog: Catalog = await (await request.get('./data/catalog.json')).json()
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('console', msg => {
    if (msg.type() === 'error') errors.push(msg.text())
  })
  const download = page.getByRole('link',{name:'Download .sc'})
  const angle = page.getByRole('slider',{name:'Input angle'})
  for (const item of catalog.items.filter(isDrive)) {
    await test.step(item.name, async () => {
      for (const v of item.variants) {
        await page.goto('./' + href(route(item,v)))
        await expect(download, v.model).toHaveAttribute('href', v.model)
        await expect(page.locator('.viewer canvas')).toHaveAccessibleName(item.name + ' ' + v.id)
        await expect(angle, v.model).toBeVisible({timeout:30000})
        await angle.fill('45')
        await expect(page.locator('.motion span'), v.model).toHaveText('45°')
        const response = await request.get('./' + v.model)
        expect(response.ok(), v.model).toBeTruthy()
        expect((await response.body()).subarray(0,2).toString(), v.model).toBe('PK')
        await response.dispose()
        expect(errors, v.model).toEqual([])
      }
    })
  }
})

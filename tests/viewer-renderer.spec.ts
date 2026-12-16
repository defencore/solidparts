import { expect, test } from '@playwright/test'

test('a short return to the catalog reuses only the canvas and lighting, then expires the idle renderer', async ({page}) => {
  test.setTimeout(90000)
  let downloads = 0
  await page.route('**/data/roller-chain-drive/*.bin*', route => {
    downloads++
    return route.continue()
  })
  await page.clock.install()
  await page.goto('./#part=roller-chain-drive')
  const canvas = page.locator('.viewer canvas')
  await expect(canvas).toBeVisible({timeout:30000})
  const first = await canvas.elementHandle()
  await page.getByRole('slider',{name:'Input angle'}).fill('45')
  await page.getByRole('button',{name:'Zoom in'}).click()
  await page.evaluate(() => { location.hash = 'view=recent' })
  await expect(canvas).toHaveCount(0)
  expect(await first.evaluate(el => el.isConnected)).toBe(false)
  await page.evaluate(() => { location.hash = 'part=ball-bearing' })
  await expect(canvas).toBeVisible({timeout:30000})
  await expect(canvas).toHaveAccessibleName(/^Ball bearing /)
  expect(await canvas.evaluate((el,old) => el === old, first)).toBe(true)
  await expect(page.getByRole('slider',{name:'Input angle'})).toHaveCount(0)
  await page.evaluate(() => { location.hash = 'view=recent' })
  await expect(canvas).toHaveCount(0)
  await page.clock.fastForward(31000)
  await page.evaluate(() => { location.hash = 'part=roller-chain-drive' })
  await expect(canvas).toBeVisible({timeout:30000})
  expect(await canvas.evaluate((el,old) => el === old, first)).toBe(false)
  await expect(page.getByRole('slider',{name:'Input angle'})).toHaveValue('0')
  expect(downloads).toBe(1)
})

test('context restoration replaces the invalid lighting and reloads the selected model', async ({page}) => {
  test.setTimeout(90000)
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.goto('./#part=socket-head-cap')
  const canvas = page.locator('.viewer canvas')
  await expect(canvas).toBeVisible({timeout:30000})
  const first = await canvas.elementHandle()
  const extension = await first.evaluateHandle(el =>
    (el as HTMLCanvasElement).getContext('webgl2')?.getExtension('WEBGL_lose_context'))
  test.skip(!await extension.evaluate(ext => !!ext),'WEBGL_lose_context is unavailable')
  await extension.evaluate(ext => ext!.loseContext())
  await expect(page.locator('.viewer .model-label')).toHaveText('Reference render')
  await extension.evaluate(ext => ext!.restoreContext())
  await expect(canvas).toBeVisible({timeout:30000})
  expect(await canvas.evaluate((el,old) => el === old, first)).toBe(false)
  await expect(canvas).toHaveAccessibleName(/^Socket head cap screw /)
  await expect(page.getByRole('link',{name:'Download .sc',exact:true})).toHaveAttribute('href','data/socket-head-cap/model.sc')
  expect(errors).toEqual([])
})

import { test, expect } from '@playwright/test'
import { encodeRecipe } from '../src/recipes'
import { strFromU8, unzipSync } from 'fflate'

test.describe('local CAD generator', () => {
  test.setTimeout(180000)

  test('custom screw thread, seat and bookmarks refer to the generated size', async ({page},info) => {
    await page.goto('./#part=socket-head-cap&size=m6-20')
    await page.getByRole('button',{name:'Custom',exact:true}).click()
    const length = page.getByRole('spinbutton',{name:'Length',exact:true})
    const thread = page.getByRole('spinbutton',{name:'Thread length'})
    const standard = page.getByRole('combobox',{name:'Standard'})
    const generate = page.getByRole('button',{name:'Generate model'})
    const download = page.getByRole('link',{name:'Download .sc'})
    await expect(standard.locator('option')).toHaveCount(17)
    const diameter = page.getByRole('combobox',{name:'Thread',exact:true})
    await diameter.selectOption('10')
    await standard.selectOption('ISO 2009')
    await expect(diameter).toHaveValue('6')
    await expect(diameter.locator('option')).toHaveText(['M3','M4','M5','M6'])
    await expect(page.locator('.custom-fields')).toContainText('Length includes the head')
    await standard.selectOption('ISO 4762')
    await length.fill('37.25')
    await thread.fill('17.75')
    await expect(download).toHaveCount(0)
    await generate.click()
    const code = encodeRecipe([6,37.25,17.75,0])
    const root = '/api/designs/socket-head-cap/'+code+'/'
    await expect(download).toHaveAttribute('href',root+'model.sc',{timeout:90000})
    await expect(page.locator('.model-label')).toHaveText('3D view',{timeout:30000})
    const file = await page.request.get(root+'model.sc')
    const doc = strFromU8(unzipSync(await file.body())['document.json'])
    expect(doc).toContain('37.25')
    expect(doc).toContain('17.75')
    await expect(page.getByRole('link',{name:'Seat tool .sc'})).toHaveAttribute('href',root+'seat.sc')
    await page.getByLabel('Include seat tool').check()
    await expect(download).toHaveAttribute('href',root+'kit.sc')
    await page.getByRole('button',{name:'Save Socket head cap screw',exact:true}).click()
    await page.getByRole('link',{name:'Saved parts'}).click()
    await page.locator('.part a').click()
    await page.reload()
    await expect(thread).toHaveValue('17.75')
    await expect(download).toHaveAttribute('href',root+'kit.sc',{timeout:20000})
    await expect(page.locator('.model-label')).toHaveText('3D view',{timeout:30000})
    if (!process.env.CI) await page.screenshot({path:info.outputPath('custom-screw.png')})
    await thread.fill('50')
    await expect(download).toHaveCount(0)
    await generate.click()
    await expect(page.getByRole('alert')).toContainText('Thread length',{timeout:15000})
    await expect(download).toHaveCount(0)
    await standard.selectOption('ISO 4014')
    await thread.fill('')
    await generate.click()
    await expect(page.getByRole('heading',{level:1})).toHaveText('Partially threaded hex bolt')
    await expect(download).toHaveAttribute('href',/hex-bolt.*kit.sc/,{timeout:90000})
    await expect(page.locator('.title-row .meta')).toContainText('18 mm')
  })

  test('a shared planetary link rebuilds a five-body stage and reports the actual ratio', async ({page},info) => {
    await page.goto('./#part=planetary-gear-set')
    await page.getByRole('button',{name:'Custom',exact:true}).click()
    const inputs = ['Module','Target ratio','Face width','Sun bore','Planet bore','Sun teeth']
    const values = [2,4.765,13,11,9,24]
    for (const [i,name] of inputs.entries()) {
      await page.getByRole('spinbutton',{name,exact:true}).fill(String(values[i]))
    }
    await page.getByRole('button',{name:'Generate model'}).click()
    await expect(page.getByRole('slider',{name:'Input angle'})).toBeVisible({timeout:110000})
    await expect(page.locator('.speed')).toContainText('4.75:1')
    await expect(page.locator('.speed')).toContainText('4.765:1')
    await expect(page.locator('.speed')).toContainText('24 / 33 / 90')
    await page.getByLabel('Input (rpm)').fill('190')
    await expect(page.getByLabel('Calculated speed')).toHaveText('40 rpm')
    const url = new URL(page.url())
    expect(url.hash).toBe('#part=planetary-gear-set&size='+encodeRecipe(values))
    if (!process.env.CI) await page.screenshot({path:info.outputPath('custom-planets.png')})
    await page.setViewportSize({width:360,height:800})
    await page.reload()
    await expect(page.getByRole('spinbutton',{name:'Target ratio'})).toHaveValue('4.765')
    await expect(page.getByRole('slider',{name:'Input angle'})).toBeVisible({timeout:20000})
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
    if (!process.env.CI) await page.screenshot({path:info.outputPath('custom-planet-mobile.png'),fullPage:true})
  })
})

test('custom helical wheel uses the requested hand, bore and helix angle', async ({page}, info) => {
  test.setTimeout(120000)
  await page.goto('./#part=helical-gear')
  await page.getByRole('button',{name:'Custom',exact:true}).click()
  const values = [1.75,25,14,10,18,1]
  for (const [i,label] of ['Module','Teeth','Face width','Bore','Helix angle'].entries()) {
    await page.getByRole('spinbutton',{name:label,exact:true}).fill(String(values[i]))
  }
  await page.getByRole('combobox',{name:'Hand',exact:true}).selectOption({label:'Left'})
  await page.getByRole('button',{name:'Generate model'}).click()
  await expect(page.locator('.model-label')).toHaveText('3D view',{timeout:90000})
  await expect(page.locator('.title-row .meta')).toContainText('18° helix')
  await expect(page.locator('.title-row .meta')).toContainText('Left')
  await expect(page.getByRole('link',{name:'Download .sc'})).toHaveAttribute('href',
    '/api/designs/helical-gear/'+encodeRecipe(values)+'/model.sc')
  await expect(page.locator('.pitch strong')).toHaveText('43.75 mm')
  if (!process.env.CI) await page.screenshot({path:info.outputPath('custom-gear.png')})
})

test('a direct .sc URL works before visiting the configuration page', async ({request}) => {
  test.setTimeout(90000)
  const prefix = '/api/designs/flat-belt-drive/'
  const id = encodeRecipe([56,1.6,13.25,168])
  const base = prefix+id+'/'
  const [file, duplicate] = await Promise.all([request.get(base+'model.sc',{headers:{Origin:'https://app.solidcraft.io'}}),
    request.get(base+'model.sc')])
  expect(file.ok()).toBeTruthy()
  expect(file.headers()['access-control-allow-origin']).toBe('https://app.solidcraft.io')
  expect((await file.body()).equals(await duplicate.body())).toBeTruthy()
  expect(unzipSync(await file.body())['document.json']).toBeDefined()
  const meta = await (await request.get(base+'config.json')).json()
  expect(meta.options['Belt width']).toBe('13.25 mm')
  expect(meta.options.Ratio).toBe('1.6:1')
  expect((await request.get(prefix+'v1_0_0_0_0/model.sc')).status()).toBe(400)
  expect((await request.get(base+'kit.sc')).status()).toBe(404)
  expect((await request.post(base+'model.sc')).status()).toBe(405)
})

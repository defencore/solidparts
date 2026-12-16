import { catalogOrigin } from '../tools/site.mjs'
import { test, expect } from '@playwright/test'
import { existsSync } from 'node:fs'
import { encodeRecipe } from '../src/recipes'

test('shared EDM bearings move in both previews and open in standalone SolidCraft assemblies', async ({page,context}) => {
  test.setTimeout(240000)
  const hasEditor = existsSync('.cache/solidcraft-web/build.json') && !process.env.TEST_BASE_URL
  for (const [id,count] of [['edm-dancer-feed',173],['wire-edm-xy',239]] as const) {
    await page.goto('./#part='+id)
    const view = page.getByLabel('Inspect assembly')
    await expect(view).toBeVisible({timeout:30000})
    await view.selectOption('Straightening')
    await page.getByRole('button',{name:/^Axes ·/}).click()
    const first = page.locator('.axis-readings div').filter({hasText:'Y roll 1 spin'}).locator('strong')
    await expect(first).toHaveText('0°')
    await page.getByLabel('Cycle step').selectOption('1')
    await expect(first).toHaveText('160°')
    const file = 'data/'+id+'/model.sc'
    await expect(page.getByRole('link',{name:'Download .sc'})).toHaveAttribute('href',file)
    if (!hasEditor) continue
    const editor = await context.newPage()
    await editor.route('**/*', route => new URL(route.request().url()).origin === new URL(page.url()).origin
      ? route.continue() : route.abort())
    await editor.goto('/solidcraft/?open='+encodeURIComponent('/'+file))
    await expect.poll(()=>editor.evaluate(async () => {
      const cad = (window as unknown as {solidcraft?:{inspect:()=>Promise<{bodies:unknown[]}>}}).solidcraft
      return (await cad?.inspect())?.bodies?.length
    }),{timeout:90000}).toBe(count)
    await editor.close()
  }
})

test('the local SolidCraft editor opens custom and catalog models through ?open=', async ({page,context},info) => {
  test.skip(!existsSync('.cache/solidcraft-web/build.json'), 'Install the optional editor with npm run editor')
  test.setTimeout(240000)
  await context.route('**/*',route => {
    const url = new URL(route.request().url())
    return ['127.0.0.1','localhost'].includes(url.hostname) ? route.continue() : route.abort()
  })
  for (const [item,size,bodyCount] of [
    ['socket-head-cap','m6-20',1],
    ['planetary-gear-set','m1-s18-p18-r54',5],
    ['socket-head-cap',encodeRecipe([6,37.25,17.75,0]),1],
    ['planetary-gear-set',encodeRecipe([1.375,3.9,9.32,10,7,0]),5],
    ['helical-gear-pair','m2-z20-z30-w16',2]
  ] as const) {
    await page.goto('./#part='+item+'&size='+size)
    const link = page.getByRole('link',{name:'Open in SolidCraft',exact:true})
    await expect(link).toBeVisible({timeout:60000})
    const file = await page.getByRole('link',{name:'Download .sc'}).getAttribute('href')
    const address = new URL((await link.getAttribute('href'))!)
    const path = new URL(file!,page.url()).pathname
    const download = context.waitForEvent('response',{predicate:r => r.url()===new URL(file!,page.url()).href,timeout:60000})
    const tab = context.waitForEvent('page')
    if (address.origin === 'https://app.solidcraft.io') {
      // A published file points to the hosted editor. Exercise the same bytes
      // in the local Web build without contacting production.
      expect(address.searchParams.get('open')).toBe(catalogOrigin + path)
      const local = await context.newPage()
      await local.goto('/solidcraft/?open='+encodeURIComponent(path))
    } else {
      expect(address.pathname).toBe('/solidcraft/')
      expect(address.searchParams.get('open')).toBe(path)
      await link.click()
    }
    const editor = await tab
    expect((await download).ok()).toBeTruthy()
    await expect.poll(async () => editor.evaluate(async () => {
      const cad = (window as unknown as {solidcraft?:{inspect:()=>Promise<{bodies:unknown[]}>}}).solidcraft
      return (await cad?.inspect())?.bodies?.length
    }),{timeout:45000}).toBe(bodyCount)
    if (size === 'm6-20' || size === 'm1-s18-p18-r54') {
      const screw = item === 'socket-head-cap'
      const result = await editor.evaluate(async screw => {
        const cad = (window as unknown as {solidcraft:{execute:(command:string, params?:object)=>Promise<any>}}).solidcraft
        const table = await cad.execute('config.table')
        const changes = screw ? {Length:'37.25 mm',FullThread:'0',ThreadLength:'17.75 mm'} :
          {Ratio:'3.5',Module:'1.75 mm',FaceWidth:'10.5 mm',SunBore:'10 mm',PlanetBore:'8 mm'}
        const edit = await cad.execute('parameters.change',{changes})
        const measure = await cad.execute('inspect.measure')
        return {rows:table.rows.length,errors:edit.errors, bodies:measure.bodies, size:measure.size_mm}
      },screw)
      expect(result.rows).toBeGreaterThan(1)
      expect(result.errors).toEqual([])
      expect(result.bodies).toHaveLength(bodyCount)
      expect(result.bodies.every((b:{closed:boolean})=>b.closed)).toBeTruthy()
      if (!process.env.CI) {
        await editor.mouse.click(844,94)
        await editor.waitForTimeout(500)
      }
    }
    if (!process.env.CI) await editor.screenshot({path:info.outputPath(item+'-'+size+'.png')})
    await editor.close()
  }
})

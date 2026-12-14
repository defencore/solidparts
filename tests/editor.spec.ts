import { test, expect } from '@playwright/test'
import { existsSync } from 'node:fs'
import { encodeRecipe } from '../src/recipes'

test('the local SolidCraft editor opens custom and catalog models through ?open=', async ({page,context},info) => {
  test.skip(!existsSync('.cache/solidcraft-web/build.json'), 'Install the optional editor with npm run editor')
  test.setTimeout(240000)
  await context.route('**/*',route => {
    const url = new URL(route.request().url())
    return ['127.0.0.1','localhost'].includes(url.hostname) ? route.continue() : route.abort()
  })
  for (const [item,size,bodyCount] of [
    ['socket-head-cap',encodeRecipe([6,37.25,17.75,0]),1],
    ['planetary-gear-set',encodeRecipe([1.375,3.9,9.32,10,7,0]),5],
    ['helical-gear-pair','m2-z20-z30-w16',2]
  ] as const) {
    await page.goto('./#part='+item+'&size='+size)
    const link = page.getByRole('link',{name:'Open in SolidCraft',exact:true})
    await expect(link).toBeVisible({timeout:60000})
    const file = await page.getByRole('link',{name:'Download .sc'}).getAttribute('href')
    const address = new URL((await link.getAttribute('href'))!)
    expect(address.pathname).toBe('/solidcraft/')
    expect(address.searchParams.get('open')).toBe(new URL(file!,page.url()).pathname)
    const download = context.waitForEvent('response',{predicate:r => r.url()===new URL(file!,page.url()).href,timeout:60000})
    const tab = context.waitForEvent('page')
    await link.click()
    const editor = await tab
    expect((await download).ok()).toBeTruthy()
    await expect.poll(async () => editor.evaluate(async () => {
      const cad = (window as unknown as {solidcraft?:{inspect:()=>Promise<{bodies:unknown[]}>}}).solidcraft
      return (await cad?.inspect())?.bodies?.length
    }),{timeout:45000}).toBe(bodyCount)
    if (!process.env.CI) await editor.screenshot({path:info.outputPath(item+'-'+size+'.png')})
    await editor.close()
  }
})

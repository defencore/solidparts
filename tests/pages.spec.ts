import { test, expect } from '@playwright/test'

// Exercise the production origin against the local build. No editor or CAD
// middleware is available when a browser requests files from GitHub Pages.
test('Pages opens the same editable file that the user downloads', async ({page,request}) => {
  const host = 'https://solidparts.defencore.com/'
  const requests: string[] = []
  await page.route('**/*', async route => {
    const url = route.request().url()
    if (!url.startsWith(host) || url.startsWith(host+'api/') || url.startsWith(host+'solidcraft/')) {
      requests.push(url)
      return route.abort()
    }
    const response = await request.get('./' + url.slice(host.length))
    await route.fulfill({response})
    await response.dispose()
  })
  for (const [slug,model,controls] of [
    ['socket-head-cap','socket-head-cap/model.sc',['Length','ThreadLength']],
    ['socket-head-cap&kit=yes','socket-head-cap/kits/m6-20.sc',['ThreadLength']],
    ['planetary-gear-set','planetary-gear-set/model.sc',['Module','Ratio','PlanetBore','SunBore','FaceWidth','3.2:1']]
  ] as const) {
    await page.goto(host + '#part=' + slug)
    await expect(page.getByRole('button',{name:'Custom',exact:true})).toHaveCount(0)
    const file = 'data/' + model
    await expect(page.getByRole('link',{name:'Download .sc'})).toHaveAttribute('href',file)
    const link = page.getByRole('link',{name:'Open in SolidCraft',exact:true})
    await expect(link).toHaveAttribute('href','https://app.solidcraft.io/?open='+encodeURIComponent(host+file))
    for (const name of ['Config Table',...controls]) await expect(page.locator('.native-controls')).toContainText(name)
  }
  expect(requests).toEqual([])
})

import { test, expect } from '@playwright/test'

// Exercise the production origin against the local build. No editor or CAD
// middleware is available when a browser requests files from GitHub Pages.
test('Pages opens the same editable file that the user downloads', async ({page,request}) => {
  const host = 'https://solidparts.io/'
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
    ['socket-head-cap','socket-head-cap/model.sc',['Length','FullThread','ThreadLength']],
    ['socket-head-cap&kit=yes','socket-head-cap/kits/m6-20.sc',['ThreadLength']],
    ['socket-head-cap&size=m6-30','socket-head-cap/variants/m6-30.sc',['FullThread']],
    ['slotted-countersunk','slotted-countersunk/model.sc',['FullThread','ThreadLength']],
    ['plastic-pan-head&kit=yes','plastic-pan-head/kits/d3-10.sc',['Pitch','FullThread','Grip','PilotDiameter']],
    ['pilot-test-strip','pilot-test-strip/model.sc',['HoleOffset']],
    ['nylon-lock-nut','nylon-lock-nut/model.sc',['Width','Height']],
    ['hex-bolt&size=m16-80&kit=yes','hex-bolt/kits/m16-80.sc',['Length','FullThread','ThreadLength']],
    ['dog-point-set-screw','dog-point-set-screw/model.sc',['DogLength','PointDiameter']],
    ['cross-raised-countersunk','cross-raised-countersunk/model.sc',['ThreadLength']],
    ['shoulder-screw','shoulder-screw/model.sc',['ShoulderLength','ShoulderDiameter']],
    ['clevis-pin','clevis-pin/model.sc',['EndDistance','HoleDiameter']],
    ['chamfered-washer','chamfered-washer/model.sc',['Bore','Chamfer']],
    ['grade-c-hex-nut','grade-c-hex-nut/model.sc',['Width','Height']],
    ['large-grade-c-washer&size=m3p5','large-grade-c-washer/variants/m3p5.sc',['Bore','Outer','Height']],
    ['headless-clevis-pin','headless-clevis-pin/model.sc',['EndDistance','HoleDiameter']],
    ['miniature-ball-bearing','miniature-ball-bearing/model.sc',['Bore','OuterDiameter','Width']],
    ['ball-bearing&size=6040','ball-bearing/variants/6040.sc',['Bore','OuterDiameter','Width']],
    ['tapered-roller-bearing','tapered-roller-bearing/model.sc',['CupWidth','ConeWidth']],
    ['flanged-ball-bearing','flanged-ball-bearing/model.sc',['FlangeDiameter','FlangeThickness']],
    ['flanged-linear-bearing','flanged-linear-bearing/model.sc',['BoltCircle','CounterboreDepth']],
    ['two-bolt-flange-bearing','two-bolt-flange-bearing/model.sc',['FlangeLength','BoltSpacing']],
    ['e-clip','e-clip/model.sc',['RingSize','Thickness','Opening']],
    ['jis-e-clip','jis-e-clip/model.sc',['RingSize','WebWidth']],
    ['shaft-wire-ring','shaft-wire-ring/model.sc',['WireDiameter','Installed']],
    ['hooked-double-torsion-spring','hooked-double-torsion-spring/model.sc',['Turns','EyeDiameter','BridgeLength']],
    ['hooked-spiral-spring','hooked-spiral-spring/model.sc',['InnerTabLength','HookGap','HookLength']],
    ['d-shaft','d-shaft/model.sc',['Diameter','Length','FlatDepth']],
    ['spur-gear-pair&mount=output-keyed-10','spur-gear-pair/mounts/m1-5-z20-z40/output-keyed-10.sc',['OutputBore','ShaftKeyWidth','ShaftKeyDepth']],
    ['spur-gear-pair&mount=output-external-10','spur-gear-pair/mounts/m1-5-z20-z40/output-external-10.sc',['OutputBore','ShaftKeyWidth','ShaftKeyDepth']],
    ['planetary-gear-set&mount=sun-hex-6','planetary-gear-set/mounts/m1-s18-p18-r54/sun-hex-6.sc',['SunBore']],
    ['planetary-gear-set&mount=sun-d-6','planetary-gear-set/mounts/m1-s18-p18-r54/sun-d-6.sc',['SunBore','ShaftFlatDepth']],
    ['planetary-gear-set','planetary-gear-set/model.sc',['Module','Ratio','PlanetBore','SunBore','FaceWidth','3.2:1']]
  ] as const) {
    await page.goto(host + '#part=' + slug)
    await expect(page.getByRole('button',{name:'Custom',exact:true})).toHaveCount(0)
    const guide = page.locator('.parameter-guide')
    await expect(guide).toContainText('Expression')
    if (slug.includes('m6-30')) {
      for (const label of ['24 mm of thread', 'FullThread = 1', 'FullThread = 0', 'ThreadLength = 15 mm'])
        await expect(guide).toContainText(label)
    }
    const file = 'data/' + model
    await expect(page.getByRole('link',{name:'Download .sc'})).toHaveAttribute('href',file)
    const link = page.getByRole('link',{name:'Open in SolidCraft',exact:true})
    await expect(link).toHaveAttribute('href','https://app.solidcraft.io/?open='+encodeURIComponent(host+file))
    for (const name of ['Config Table',...controls]) await expect(page.locator('.native-controls')).toContainText(name)
  }
  expect(requests).toEqual([])
})

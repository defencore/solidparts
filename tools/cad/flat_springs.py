"""Build and verify unloaded disc, leaf and curved washer springs."""
from math import dist, isclose, pi, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

from bearing_series import activate, template
from hardware import mm, profile
from motion import ROOT, Part, run


# DIN 2093 series B. Outside diameter, bore, stock thickness and free height.
DISCS = [
    (20, 10.2, .8, 1.35), (8, 4.2, .3, .55), (10, 5.2, .4, .7),
    (12.5, 6.2, .5, .85), (16, 8.2, .6, 1.05), (25, 12.2, .9, 1.6),
    (31.5, 16.3, 1.25, 2.15), (40, 20.4, 1.5, 2.65), (50, 25.4, 2, 3.4),
    (63, 31, 2.5, 4.25), (80, 41, 3, 5.3), (100, 51, 3.5, 6.3),
]
# DIN 137 form A. Screw size, bore, outside diameter, thickness and maximum free height.
WASHERS = [
    (6, 6.4, 11, .5, 2.2), (2, 2.2, 4.5, .3, 1), (2.5, 2.6, 5.5, .3, 1.1),
    (3, 3.2, 6, .4, 1.3), (3.5, 3.7, 7, .4, 1.4), (4, 4.3, 8, .5, 1.6),
    (5, 5.3, 10, .5, 1.8), (7, 7.4, 12, .5, 2.4), (8, 8.4, 15, .5, 3.4),
    (10, 10.5, 18, .8, 4),
]
# Custom layout presets. Span, width, thickness, camber and center hole diameter.
LEAVES = [
    (80, 20, 1.5, 8, 6.4), (30, 8, .6, 2, 3.2), (40, 10, .8, 3, 3.2),
    (50, 12, 1, 4, 4.3), (65, 15, 1.2, 5, 5.3), (100, 25, 2, 10, 8.4),
    (150, 30, 2.5, 15, 10.5), (200, 40, 3, 20, 13),
]
FAMILIES = {
    'disc-spring': {f'D{d}': dict(OuterDiameter=d, Bore=b, Thickness=t, FreeHeight=h)
                    for d, b, t, h in DISCS},
    'curved-spring-washer': {f'M{m}': dict(Bore=b, OuterDiameter=d, Thickness=t, FreeHeight=h)
                             for m, b, d, t, h in WASHERS},
    'leaf-spring': {f'L{length}': dict(Length=length, Width=w, Thickness=t, Camber=c, MountBore=b)
                    for length, w, t, c, b in LEAVES},
}
NOTES = {
    'Thickness': 'Stock thickness measured normal to the sheet.',
    'Bore': 'Through hole diameter on the Z axis. Keep smaller than OuterDiameter.',
    'OuterDiameter': 'Outside diameter in plan view.',
    'FreeHeight': 'Full unloaded height along Z, including the material thickness.',
    'Length': 'Unloaded straight-line distance between the two tips along X.',
    'Width': 'Width of the strip along Y. Keep greater than MountBore.',
    'Camber': 'Height beneath the crown above the tips. Use a positive value less than half the span.',
    'MountBore': 'Diameter of the hole through the center of the strip.',
}


def disc(name, dims):
    # Solve H = span * slope + t * sqrt(1 + slope²). Keeping the sloped
    # faces a normal distance t apart makes both H and t editable.
    p = Part(**dims, RadialSpan='(OuterDiameter - Bore) / 2',
             Aspect='RadialSpan / Thickness', HeightRatio='FreeHeight / Thickness',
             Slope='(HeightRatio^2 - 1) / (Aspect * HeightRatio + sqrt(Aspect^2 + HeightRatio^2 - 1))',
             Rise='RadialSpan * Slope', AxialWall='FreeHeight - Rise')
    p.steps.extend(profile('Conical section', [
        ['Bore/2', '-Rise'], ['OuterDiameter/2', 0],
        ['OuterDiameter/2', '-AxialWall'], ['Bore/2', '-FreeHeight'],
    ]))
    p.add('solid.revolve', name='Turn conical ring', axis='Z', body_name=name)
    p.finish(name, '#9ca8b3')
    return p


def bowed(name, dims):
    leaf = 'Length' in dims
    length, width = ('Length', 'Width') if leaf else ('OuterDiameter', 'OuterDiameter')
    extras = dict(FreeHeight='Camber + Thickness') if leaf else dict(Camber='FreeHeight - Thickness')
    p = Part(**dims, **extras,
             BendRadius=f'{length} * {length} / (8 * Camber) + Camber / 2',
             AxisHeight='Camber - BendRadius')
    if leaf:
        p.add('solid.box', name='Strip blank', body_name=name, length='Length', width='Width',
              height='FreeHeight + 2 mm', corner=['-Length/2', '-Width/2', -1])
    else:
        p.cylinder('Washer blank', 'OuterDiameter', 'FreeHeight + 2 mm', -1, body_name=name)
    # Two concentric cylinders create an exact circular bend, even after
    # an edit to the chord, camber or material thickness.
    for label, op, radius in [('Crown', 'intersect', 'BendRadius + Thickness'),
                              ('Underside', 'cut', 'BendRadius')]:
        p.add('solid.cylinder', name=label, operation=op, diameter=f'2 * ({radius})',
              axis='Y', height=width+' + 2 mm', base=[0, '-'+width+'/2 - 1 mm', 'AxisHeight'])
    p.bore('FreeHeight', 'MountBore' if leaf else 'Bore')
    p.finish(name, '#72849a' if leaf else '#afbac6')
    return p


def verify(path, code, table, slug):
    dims = table[code]
    checks = Part()
    checks.add('config.table')
    checks.add('inspect.measure')
    edited = {key: v * 1.1 for key, v in dims.items()}
    edited['Thickness'] = dims['Thickness'] * .95
    checks.add('parameters.change', changes={k: mm(v) for k, v in edited.items()})
    checks.add('inspect.measure')
    switch = next(reversed(table)) if code == next(iter(table)) else next(iter(table))
    checks.add('config.activate', row=switch, refuse_failures=True)
    checks.add('inspect.measure')
    active, initial, change, resized, new, switched = run(checks.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)
    assert not change['errors'] and new['matches'] and new['active'] == switch
    for report, p in [(initial, dims), (resized, edited), (switched, table[switch])]:
        body, = report['bodies']
        assert body['closed'] and body['volume_mm3'] > 0 and body['kernel']['shells'] == 1
        t = p['Thickness']
        if slug == 'leaf-spring':
            x, y, z = p['Length']/2, p['Width']/2, p['Camber']+t
        else:
            x = y = p['OuterDiameter']/2
            z = p['FreeHeight']
        box = body['bbox']
        assert dist(box['min'], [-x, -y, 0]) < .002, (code, p, box)
        assert dist(box['max'], [x, y, z]) < .002, (code, p, box)
        if slug == 'disc-spring':
            r = p['Bore']/2
            axial = body['volume_mm3'] / (pi * (x*x - r*r))
            normal = axial / sqrt(1 + ((z-axial) / (x-r))**2)
            assert isclose(normal, t, abs_tol=1e-5), (code, normal, t)
        else:
            area = (4*x*y - pi*(p['MountBore']/2)**2 if slug == 'leaf-spring'
                    else pi*(x*x - (p['Bore']/2)**2))
            assert body['volume_mm3'] > area * t


def metadata(slug, code, d):
    specs = {'Thickness': mm(d['Thickness']), 'Material': 'Steel'}
    if slug == 'leaf-spring':
        options = {'Length': mm(d['Length'])}
        specs.update(Width=mm(d['Width']), Camber=mm(d['Camber']))
        seat = {'Center hole': mm(d['MountBore']), 'Free height': mm(d['Camber']+d['Thickness'])}
    else:
        options = {'Outside diameter': mm(d['OuterDiameter'])}
        if slug == 'curved-spring-washer':
            options = {'Screw size': code}
            specs['Outside diameter'] = mm(d['OuterDiameter'])
        specs['Bore'] = mm(d['Bore'])
        seat = {'Free height': mm(d['FreeHeight'])}
    return dict(id=code.lower().replace('.', 'p'), options=options, specs=specs, seat=seat)


def generate(slug):
    folder = ROOT / 'springs' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    table = FAMILIES[slug]
    first = next(iter(table))
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        geometry = disc if slug == 'disc-spring' else bowed
        doc = template(geometry(name, table[first]), name, table, root)
        assert set(doc['favorites']) == set(table[first])
        for param in doc['params']:
            if param['name'] in NOTES:
                param['comment'] = NOTES[param['name']]
        for code, dims in table.items():
            variant = metadata(slug, code, dims)
            path = root / ('model.sc' if code == first else 'variants/' + variant['id'] + '.sc')
            path.parent.mkdir(exist_ok=True)
            activate(doc, code, dims, path)
            verify(path, code, table, slug)
            lines.append('  - ' + json.dumps(variant))
        for path in [root / 'model.sc', *(root / 'variants').glob('*.sc')]:
            dest = folder / path.relative_to(root)
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(path.read_bytes())
    item.write_text('\n'.join(lines) + '\n')
    print(f'Checked {slug}: {len(table)} sizes')


if __name__ == '__main__':
    for family in sys.argv[1:] or FAMILIES:
        generate(family)

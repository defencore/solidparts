"""Build native SolidCraft coil springs and verify each selectable wire shape."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from motion import ROOT, Part, run

COMPRESSION = 'compression-spring'
EXTENSION = 'extension-spring'
TORSION = 'torsion-spring'

# Layout presets in mm. Each row begins with wire diameter, mean diameter and complete turns.
SIZES = {
    COMPRESSION: [  # free length
        (1, 10, 8, 24), (.5, 4, 6, 9), (.8, 6, 7, 15), (1, 10, 6, 18),
        (1.5, 12, 8, 32), (2, 16, 10, 50), (3, 24, 8, 60), (4, 32, 10, 90)],
    EXTENSION: [  # pitch, eye centerline diameter
        (1, 10, 8, 1.1, 8), (.5, 4, 6, .55, 3), (.8, 6, 7, .88, 5), (1, 10, 10, 1.1, 8),
        (1.5, 12, 8, 1.65, 10), (2, 16, 10, 2.2, 12), (3, 24, 8, 3.3, 18), (4, 32, 10, 4.4, 24)],
    TORSION: [  # pitch, included angle (degrees), straight leg lengths
        (1, 10, 6, 1.1, 90, 16, 18), (.5, 4, 4, .55, 90, 8, 8), (.8, 6, 5, .88, 120, 12, 15),
        (1, 10, 6, 1.1, 180, 16, 18), (1.5, 12, 6, 1.65, 60, 22, 25), (2, 16, 8, 2.2, 90, 30, 35),
        (3, 24, 6, 3.3, 120, 45, 50), (4, 32, 8, 4.4, 90, 60, 65)],
}
EXTRA = {COMPRESSION: ['FreeLength'], EXTENSION: ['Pitch', 'EyeDiameter'],
         TORSION: ['Pitch', 'LegAngle', 'FirstLeg', 'SecondLeg']}
LABELS = {'WireDiameter': 'Wire diameter', 'MeanDiameter': 'Mean diameter', 'Turns': 'Turns',
          'FreeLength': 'Free length', 'Pitch': 'Pitch', 'EyeDiameter': 'Eye diameter',
          'LegAngle': 'Leg angle', 'FirstLeg': 'First leg', 'SecondLeg': 'Second leg'}
COMMENTS = {
    'WireDiameter': 'Round wire diameter. Keep it smaller than the pitch.',
    'MeanDiameter': 'Diameter at the wire centerline. Outside diameter includes one wire diameter.',
    'Turns': 'Winding count. Use whole turns for end eyes or legs.',
    'FreeLength': 'Overall unloaded length. Keep it above (Turns + 1) * WireDiameter.',
    'Pitch': 'Axial advance per turn. Allow a gap between the wire surfaces.',
    'EyeDiameter': 'Diameter at the eye centerline. Subtract WireDiameter for the clear opening.',
    'LegAngle': 'Included angle between the free arms, from 0 to 180 degrees.',
    'FirstLeg': 'Straight length of the first leg from its tangent point.',
    'SecondLeg': 'Straight length of the second leg from its tangent point.',
}


def expression(name, number):
    suffix = {'Turns': '', 'LegAngle': ' deg'}.get(name, ' mm')
    return f'{number:g}{suffix}'


def table_for(slug):
    columns = ['WireDiameter', 'MeanDiameter', 'Turns', *EXTRA[slug]]
    codes = {COMPRESSION: 'wdnl', EXTENSION: 'wdnpe', TORSION: 'wdnpa'}[slug]
    table = {}
    for row in SIZES[slug]:
        key = '-'.join(f'{prefix}{n:g}' for prefix, n in zip(codes, row)).replace('.', 'p')
        assert key not in table
        table[key] = dict(zip(columns, row, strict=True))
    return table


def hooks(p):
    # First turn inwards through 180 degrees in the XY plane. The wire then
    # reaches the spring axis tangentially for the eye in the YZ plane.
    for side, sign, z in [('Upper', 1, 'Rise'), ('Lower', -1, '0 mm')]:
        center = z + (' + ' if sign > 0 else ' - ') + 'EyeDiameter/2'
        for label, x, origin, axis, angle in [
            ('bend', 'MeanDiameter/2', ['MeanDiameter/4', 0, 0], [0, 0, 1], 180*sign),
            ('eye', 0, [0, 0, center], [1, 0, 0], -300*sign)
        ]:
            name = side + ' ' + label
            sketch = name + ' section'
            p.add('sketch.create', plane='XZ', name=sketch)
            p.add('sketch.circle.center', center=[x, '-'+z], diameter='WireDiameter')
            p.add('sketch.solve')
            p.add('sketch.finish')
            p.add('solid.revolve', name=name, sketch=sketch, axis=dict(origin=origin, dir=axis),
                  angle=angle, operation='join')
            p.add('browser.visibility', items=[sketch], visible=False)


def geometry(slug, dims):
    p = Part()
    for name, value in dims.items():
        p.add('parameters.add', name=name, expression=expression(name, value),
              unit={'Turns': '', 'LegAngle': 'deg'}.get(name, 'mm'), favorite=True)
    if slug == COMPRESSION:
        p.add('parameters.add', name='Pitch', expression='(FreeLength - WireDiameter) / Turns')
        turns = 'Turns'
    elif slug == TORSION:
        p.add('parameters.add', name='EndPhase', expression='180 deg - LegAngle', unit='deg')
        turns = 'round(Turns) + EndPhase / 360 deg'
    else:
        turns = 'round(Turns)'
    p.add('parameters.add', name='Rise', expression=f'Pitch * ({turns})')
    p.add('solid.coil', name='Helical winding', body_name='Spring', diameter='MeanDiameter',
          section_size='WireDiameter', axis='Z', turns=turns, pitch='Pitch')
    if slug == EXTENSION:
        hooks(p)
    elif slug == TORSION:
        p.add('solid.cylinder', name='First leg', axis=[0, -1, 0], base=['MeanDiameter/2', 0, 0],
              diameter='WireDiameter', height='FirstLeg', operation='join')
        p.add('solid.cylinder', name='Second leg', axis=['-sin(EndPhase)', 'cos(EndPhase)', 0],
              base=['MeanDiameter/2*cos(EndPhase)', 'MeanDiameter/2*sin(EndPhase)', 'Rise'],
              diameter='WireDiameter', height='SecondLeg', operation='join')
    p.finish('Spring', '#9ea8b4', .28)
    return p


def cells(dims):
    return {name: expression(name, value) for name, value in dims.items()}


def template(slug, name, table, root):
    first = next(iter(table))
    p = geometry(slug, table[first])
    p.add('config.configure', params=list(table[first]))
    p.add('config.row', name='Default', rename=first)
    for key, dims in list(table.items())[1:]:
        p.add('config.row', name=key, values=cells(dims))
    path = root / 'template.sc'
    run(p.steps, '--save', path)
    doc = read(path)
    doc['name'] = name
    for param in doc['params']:
        if not param['model'] and param['name'] in table[first]:
            param['comment'] = COMMENTS[param['name']]
    doc['configs']['row_identities'] = {
        str(row['id']): int.from_bytes(sha256(f"{name}/{row['name']}".encode()).digest()[:6], 'big')
        for row in doc['configs']['rows']}
    return doc


def envelope(dims):
    wire, diameter, count = (dims[k] for k in ('WireDiameter', 'MeanDiameter', 'Turns'))
    pitch = dims['Pitch'] if 'Pitch' in dims else (dims['FreeLength'] - wire) / count
    phase = math.radians(180 - dims.get('LegAngle', 180))
    rise = pitch * (count + phase/math.tau)
    assert diameter > wire and pitch > wire
    return wire, diameter, pitch, phase, rise


def check(dims, report, faces):
    wire, diameter, _, phase, rise = envelope(dims)
    body, = report['bodies']
    assert body['closed'] and body['material'] == 'Steel' and body['volume_mm3'] > 0
    low, high = (body['bbox'][k] for k in ('min', 'max'))
    extension = dims.get('EyeDiameter', 0) + wire/2
    assert abs(low[2] + extension) < .001 and abs(high[2] - rise - extension) < .001
    ends = [face['centroid'] for face in faces['faces'] if face['surface_type'] == 'plane']
    assert len(ends) == 2, ends
    if 'LegAngle' in dims:
        c, s = math.cos(phase), math.sin(phase)
        targets = [[diameter/2, -dims['FirstLeg'], 0],
                   [diameter/2*c - dims['SecondLeg']*s, diameter/2*s + dims['SecondLeg']*c, rise]]
        for target in targets:
            assert any(math.dist(end, target) < .001 for end in ends), (ends, target)
    else:
        for i in (0, 1):
            assert abs(high[i] - low[i] - diameter - wire) < .002
        if 'EyeDiameter' in dims:
            assert all(abs(end[0]) < .001 for end in ends)


def verify(path, key, table, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body='Spring')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('model.faces', body='Spring')
        edited = {k: (v + 1 if k == 'Turns' else 75 if k == 'LegAngle' else v*1.05)
                  for k, v in table[switch].items()}
        p.add('parameters.change', changes=cells(edited))
        p.add('inspect.measure')
        p.add('model.faces', body='Spring')
    active, initial, faces, *checks = run(p.steps, '--in', path)
    assert active['active'] == key and active['matches'] and len(active['rows']) == len(table)
    check(table[key], initial, faces)
    if switch:
        activated, report, surfaces, edit, resized, updated = checks
        assert activated['matches'] and not edit['errors']
        check(table[switch], report, surfaces)
        check(edited, resized, updated)


def metadata(key, dims):
    wire, diameter, pitch, _, rise = envelope(dims)
    options = {LABELS[k]: value.replace(' deg', '°') for k, value in cells(dims).items()}
    specs = {'Material': 'Steel', 'Outside diameter': expression('', diameter+wire),
             'Inside diameter': expression('', diameter-wire)}
    seat = {'Coil width': expression('', rise+wire)}
    if 'FreeLength' in dims:
        specs['Pitch'] = expression('', pitch)
        seat['Gap between turns'] = expression('', pitch-wire)
    if 'EyeDiameter' in dims:
        eye = dims['EyeDiameter']
        specs['Overall length'] = expression('', rise + 2*eye + wire)
        seat.update({'Eye clearance': expression('', eye-wire), 'Eye centers': expression('', rise+eye)})
    return dict(id=key, options=options, specs=specs, seat=seat)


def generate(slug):
    folder = ROOT / 'springs' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    table = table_for(slug)
    first, last = next(iter(table)), next(reversed(table))
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        doc = template(slug, name, table, root)
        paths = []
        for key, dims in table.items():
            path = root / ('model.sc' if key == first else f'variants/{key}.sc')
            path.parent.mkdir(exist_ok=True)
            values = cells(dims)
            current = dict(doc, name=f'{name} {key}', configs=dict(doc['configs'], active=key))
            current['params'] = [dict(p, expr=values[p['name']]) if p['name'] in values else p for p in doc['params']]
            write(path, current)
            verify(path, key, table, last if key == first else first if key == last else None)
            paths.append(path)
            lines.append('  - ' + json.dumps(metadata(key, dims), ensure_ascii=False))
            print('Checked', slug, key, flush=True)
        (folder / 'variants').mkdir(exist_ok=True)
        for path in paths:
            (folder / path.relative_to(root)).write_bytes(path.read_bytes())
        item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=SIZES)
    args = parser.parse_args()
    for slug in [args.item] if args.item else SIZES:
        generate(slug)

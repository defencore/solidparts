"""Generate mirrored torsion springs as one editable wire with two end faces."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from coil_springs import COMMENTS, LABELS, cells
from configure_pairs import read, write
from motion import ROOT, Part, run

STRAIGHT = 'double-torsion-spring'
HOOKED = 'hooked-double-torsion-spring'
EYE_ANGLE = 285
FIELDS = ['WireDiameter', 'MeanDiameter', 'Turns', 'Pitch', 'Spacing',
          'BridgeLength', 'LegLength', 'EyeDiameter']
SIZES = [
    (1, 10, 4, 1.1, 12, 12, 25, 5),
    (.5, 4, 3, .55, 5, 5, 10, 2.5),
    (.8, 6, 4, .88, 8, 8, 16, 4),
    (1.5, 12, 5, 1.65, 16, 16, 35, 7.5),
    (2, 16, 5, 2.2, 20, 20, 45, 10),
    (3, 24, 6, 3.3, 30, 30, 65, 15),
]
LABEL = dict(LABELS, Spacing='Spacing', BridgeLength='Bridge length', LegLength='Leg length')
COMMENT = dict(COMMENTS,
               Turns='Whole turns in each winding. Both coils update together.',
               Spacing='Distance between the two inner winding ends, center to center. Exceed 3 wire diameters.',
               BridgeLength='Distance from the winding axis to the crossbar center. Exceed 1.5 wire diameters.',
               LegLength='Straight length from each outer winding to its free end or the start of its eye.',
               EyeDiameter='Diameter at the eye centerline. Use at least four wire diameters.')


def table_for(slug):
    table = {}
    for row in SIZES:
        dims = dict(zip(FIELDS, row, strict=True))
        if slug == STRAIGHT:
            del dims['EyeDiameter']
        key = '-'.join(f'{prefix}{n:g}' for prefix, n in zip('wdnpsble', dims.values())).replace('.', 'p')
        assert key not in table
        table[key] = dims
    return table


def bend(p, label, y, z, center_z, angle):
    # A circle on SolidCraft's XZ plane uses local coordinates (x, -z).
    sketch = label + ' section'
    p.add('sketch.create', name=sketch, plane='XZ', offset=y)
    p.add('sketch.circle.center', center=['MeanDiameter/2', z], diameter='WireDiameter')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name=label, sketch=sketch, axis=dict(origin=[0, y, center_z], dir=[1, 0, 0]),
          angle=angle, operation='join')
    p.add('browser.visibility', items=[sketch], visible=False)


def wire(p, name, y, z, dy, dz, length):
    p.add('solid.cylinder', name=name, base=['MeanDiameter/2', y, z], axis=[0, dy, dz],
          height=length, diameter='WireDiameter', operation='join')


def geometry(dims):
    p = Part()
    for k, v in cells(dims).items():
        p.add('parameters.add', name=k, expression=v, unit='' if k == 'Turns' else 'mm', favorite=True)
    p.add('parameters.add', name='Rise', expression='round(Turns)*Pitch')
    p.add('parameters.add', name='BendRadius', expression='WireDiameter * 1.5')
    p.add('solid.coil', name='Winding', body_name='Spring', diameter='MeanDiameter',
          section_size='WireDiameter', axis='Z', turns='round(Turns)', pitch='Pitch')
    wire(p, 'Bridge arm', 0, 0, -1, 0, 'BridgeLength-BendRadius')
    bend(p, 'Bridge corner', 'BendRadius-BridgeLength', 0, '-BendRadius', -90)
    wire(p, 'Bridge bar', '-BridgeLength', '-BendRadius', 0, -1, 'Spacing/2-BendRadius')
    wire(p, 'Outer leg', 0, 'Rise', 1, 0, 'LegLength')
    if 'EyeDiameter' in dims:
        bend(p, 'Outer eye', 'LegLength', '-Rise', 'Rise+EyeDiameter/2', EYE_ANGLE)
    # End the half bar exactly on the reflection plane to join the windings.
    p.add('solid.mirror', name='Opposite winding and leg', bodies=['Spring'], combine=True,
          plane=dict(origin=[0, 0, '-Spacing/2'], normal=[0, 0, 1]))
    p.finish('Spring', '#9ea8b4', .28)
    return p


def template(name, table, path):
    first = next(iter(table))
    p = geometry(table[first])
    p.add('config.configure', params=list(table[first]))
    p.add('config.row', name='Default', rename=first)
    for key, dims in list(table.items())[1:]:
        p.add('config.row', name=key, values=cells(dims))
    run(p.steps, '--save', path)
    doc = read(path)
    for param in doc['params']:
        if not param['model'] and param['name'] in table[first]:
            param['comment'] = COMMENT[param['name']]
    doc['configs']['row_identities'] = {
        str(row['id']): int.from_bytes(sha256(f"{name}/{row['name']}".encode()).digest()[:6], 'big')
        for row in doc['configs']['rows']}
    return doc


def check(dims, report, faces):
    wire, mean, n, pitch, spacing, bridge, leg, eye = (dims.get(k, 0) for k in FIELDS)
    assert pitch > wire and spacing > 3*wire and bridge > 1.5*wire
    assert not eye or eye >= 4*wire
    body, = report['bodies']
    assert body['closed'] and body['kernel']['shells'] == 1 and body['material'] == 'Steel'
    rise = n*pitch
    low = [-(mean+wire)/2, -bridge-wire/2, -rise-spacing-eye-wire/2]
    high = [(mean+wire)/2, leg+(eye+wire)/2 if eye else leg, rise+eye+wire/2]
    for bound, expected in [('min', low), ('max', high)]:
        assert math.dist(body['bbox'][bound], expected) < .002, (body['bbox'], expected)
    assert abs(body['center_of_mass'][2] + spacing/2) < .001
    ends = [face['centroid'] for face in faces['faces'] if face['surface_type'] == 'plane']
    assert len(ends) == 2, ends
    angle = math.radians(EYE_ANGLE)
    y = leg + eye/2*math.sin(angle)
    z = rise + eye/2*(1-math.cos(angle))
    for target in [[mean/2, y, z], [mean/2, y, -spacing-z]]:
        assert any(math.dist(end, target) < .001 for end in ends), (ends, target)


def verify(path, key, table, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body='Spring')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('model.faces', body='Spring')
        edited = {k: v+1 if k == 'Turns' else v*1.05 for k, v in table[switch].items()}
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
    wire, mean, n, pitch, spacing, _, _, eye = (dims.get(k, 0) for k in FIELDS)
    options = {LABEL[k]: v for k, v in cells(dims).items()}
    specs = {'Material': 'Steel', 'Outside diameter': f'{mean+wire:g} mm',
             'Inside diameter': f'{mean-wire:g} mm', 'Overall width': f'{spacing+2*(n*pitch+eye)+wire:g} mm'}
    seat = {'Coil width': f'{n*pitch+wire:g} mm', 'Gap between coils': f'{spacing-wire:g} mm',
            'Bend radius': f'{1.5*wire:g} mm'}
    if eye:
        seat['Eye clearance'] = f'{eye-wire:g} mm'
    return dict(id=key, options=options, specs=specs, seat=seat)


def generate(slug):
    folder = ROOT / 'springs' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    table = table_for(slug)
    first, smallest, *_, largest = table
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        doc = template(name, table, root/'template.sc')
        paths = []
        for key, dims in table.items():
            path = root / ('model.sc' if key == first else f'variants/{key}.sc')
            path.parent.mkdir(exist_ok=True)
            values = cells(dims)
            current = dict(doc, name=f'{name} {key}', configs=dict(doc['configs'], active=key))
            current['params'] = [dict(p, expr=values[p['name']]) if p['name'] in values else p for p in doc['params']]
            write(path, current)
            verify(path, key, table, {first: largest, largest: smallest}.get(key))
            paths.append(path)
            lines.append('  - ' + json.dumps(metadata(key, dims), ensure_ascii=False))
            print('Checked', slug, key, flush=True)
        (folder / 'variants').mkdir(exist_ok=True)
        for path in paths:
            (folder / path.relative_to(root)).write_bytes(path.read_bytes())
        item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=[STRAIGHT, HOOKED])
    args = parser.parse_args()
    for slug in [args.item] if args.item else [STRAIGHT, HOOKED]:
        generate(slug)

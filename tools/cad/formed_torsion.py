"""Generate editable torsion springs with axial ends or return hooks."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from coil_springs import COMMENTS, LABELS, TORSION, cells, envelope, geometry
from configure_pairs import read, write
from hardware import mm
from motion import ROOT, Part, run

BENT = 'bent-leg-torsion-spring'
HOOK = 'hook-end-torsion-spring'
# Millimetres, whole turns and degrees. Last two lengths select straight
# terminal segments for the 90-degree bend or the 180-degree return hook.
COLUMNS = ('WireDiameter', 'MeanDiameter', 'Turns', 'Pitch', 'LegAngle',
           'FirstLeg', 'SecondLeg', 'BendRadius', 'TipLength')
SIZES = [
    (1,   10, 5, 1.12,  90, 14, 16, 2.5,  6,  5),
    (.6,   5, 4, .68,  120,  8,  9, 1.25, 3,  3),
    (.8,   8, 6, .9,   180, 12, 14, 2,    5,  4),
    (1.2, 12, 5, 1.35,  60, 16, 19, 3,    7,  6),
    (1.6, 14, 6, 1.8,   90, 20, 24, 3.5,  9,  8),
    (2,   18, 6, 2.25, 120, 27, 32, 5,   12, 10),
]
NOTES = {**COMMENTS,
         'FirstLeg': 'Straight run from the coil tangent to the first bend.',
         'SecondLeg': 'Straight run from the coil tangent to the second bend.',
         'BendRadius': 'Centerline bend radius. Keep greater than half the wire diameter.',
         'TipLength': 'Straight section after each bend. Keep shorter than both arms.'}
OPTION_NAMES = {**LABELS, 'BendRadius': 'Bend radius', 'TipLength': 'Tip length'}


def presets(slug):
    for *base, pin, hook in SIZES:
        key = '-'.join(f'{prefix}{value:g}' for prefix, value in zip('wdnpa', base)).replace('.', 'p')
        yield key, dict(zip(COLUMNS, [*base, hook if slug == HOOK else pin], strict=True))


def form_arm(p, first, hooked):
    # The sketch normal follows the XZ datum. Rotate the whole spring to
    # work on the second tangent, so its bend tracks every LegAngle edit.
    if not first:
        p.add('solid.move', name='Align second arm', bodies=['Spring'], axis=[0, 0, 1], angle='-EndPhase')
    label = 'First' if first else 'Second'
    sketch = label+' bend section'
    x = 'MeanDiameter/2'
    y = '-FirstLeg' if first else 'SecondLeg'
    z = '-BendRadius' if first else 'Rise+BendRadius'
    p.add('sketch.create', name=sketch, plane='XZ', offset=y)
    p.add('sketch.circle.center', center=[x, 0 if first else '-Rise'], diameter='WireDiameter')
    p.add('sketch.solve')
    p.add('sketch.finish')
    angle = (180 if hooked else 90) * (-1 if first else 1)
    p.add('solid.revolve', name=label+' bend', sketch=sketch, operation='join',
          axis=dict(origin=[x, y, z], dir=[1, 0, 0]), angle=angle)
    p.add('browser.visibility', items=[sketch], visible=False)
    if hooked:
        base = [x, y, '-2*BendRadius' if first else 'Rise+2*BendRadius']
        axis = [0, 1 if first else -1, 0]
    else:
        base = [x, y+('-BendRadius' if first else '+BendRadius'), z]
        axis = [0, 0, -1 if first else 1]
    p.add('solid.cylinder', name=label+' tip', operation='join', base=base, axis=axis,
          diameter='WireDiameter', height='TipLength')
    if not first:
        p.add('solid.move', name='Restore arm angle', bodies=['Spring'], axis=[0, 0, 1], angle='EndPhase')


def template(slug, name, table, root):
    key, dims = next(iter(table.items()))
    p = geometry(TORSION, dims)
    form_arm(p, True, slug == HOOK)
    form_arm(p, False, slug == HOOK)
    p.add('config.configure', params=list(COLUMNS))
    p.add('config.row', name='Default', rename=key)
    for code, values in list(table.items())[1:]:
        p.add('config.row', name=code, values=cells(values))
    path = root / 'template.sc'
    run(p.steps, '--save', path)
    doc = read(path)
    doc['name'] = name
    for param in doc['params']:
        if param['name'] in NOTES and not param['model']:
            param['comment'] = NOTES[param['name']]
    doc['configs']['row_identities'] = {
        str(row['id']): int.from_bytes(sha256(f"{name}/{row['name']}".encode()).digest()[:6], 'big')
        for row in doc['configs']['rows']}
    return doc


def check(dims, hooked, report, surfaces):
    wire, diameter, pitch, phase, rise = envelope(dims)
    bend, tip = dims['BendRadius'], dims['TipLength']
    first, second = dims['FirstLeg'], dims['SecondLeg']
    assert bend > wire/2 and 0 < tip < min(first, second)
    body, = report['bodies']
    assert body['closed'] and body['material'] == 'Steel' and body['kernel']['shells'] == 1
    # The native winding carries the circular profile in radial planes.
    winding = math.pi*diameter*rise/pitch
    length = winding + first + second + 2*tip + math.pi*bend*(2 if hooked else 1)
    assert abs(body['volume_mm3']/(math.pi*(wire/2)**2*length)-1) < .001, (dims, body)
    reach = 2*bend if hooked else bend + tip
    axial = reach + (wire/2 if hooked else 0)
    assert abs(body['bbox']['min'][2] + axial) < .001
    assert abs(body['bbox']['max'][2] - rise - axial) < .001
    ends = [face['centroid'] for face in surfaces['faces'] if face['surface_type'] == 'plane']
    assert len(ends) == 2, ends
    along = -tip if hooked else bend
    c, s = math.cos(phase), math.sin(phase)
    expected = [[diameter/2, -first-along, -reach],
                [diameter/2*c-(second+along)*s, diameter/2*s+(second+along)*c, rise+reach]]
    for target in expected:
        assert any(math.dist(end, target) < .001 for end in ends), (target, ends)


def verify(path, slug, key, table, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body='Spring')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('model.faces', body='Spring')
        edited = {k: v+1 if k == 'Turns' else 75 if k == 'LegAngle' else v*1.05
                  for k, v in table[switch].items()}
        p.add('parameters.change', changes=cells(edited))
        p.add('inspect.measure')
        p.add('model.faces', body='Spring')
    active, report, faces, *extra = run(p.steps, '--in', path)
    assert active['active'] == key and active['matches'] and len(active['rows']) == len(table)
    check(table[key], slug == HOOK, report, faces)
    if switch:
        activated, report, faces, changed, result, surfaces = extra
        assert activated['matches'] and not changed['errors']
        check(table[switch], slug == HOOK, report, faces)
        check(edited, slug == HOOK, result, surfaces)


def metadata(slug, key, dims):
    wire, diameter, pitch, _, rise = envelope(dims)
    bend, tip = dims['BendRadius'], dims['TipLength']
    extra = 2*bend+wire/2 if slug == HOOK else bend+tip
    options = {OPTION_NAMES[k]: value.replace(' deg', '°') for k, value in cells(dims).items()}
    specs = {'Material': 'Steel', 'Outside diameter': mm(diameter+wire), 'Inside diameter': mm(diameter-wire),
             'Bend angle': '180°' if slug == HOOK else '90°', 'Overall axial span': mm(rise+2*extra)}
    seat = {'Coil width': mm(rise+wire), 'Gap between turns': mm(pitch-wire)}
    if slug == HOOK:
        seat['Hook clearance'] = mm(2*bend-wire)
    else:
        seat['Axial tip diameter'] = mm(wire)
    return dict(id=key, options=options, specs=specs, seat=seat)


def build(slug):
    folder = ROOT / 'springs' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    table = dict(presets(slug))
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
            verify(path, slug, key, table, last if key == first else first if key == last else None)
            paths.append(path)
            lines.append('  - '+json.dumps(metadata(slug, key, dims), ensure_ascii=False))
            print('Checked', slug, key, flush=True)
        (folder / 'variants').mkdir(exist_ok=True)
        for path in paths:
            (folder / path.relative_to(root)).write_bytes(path.read_bytes())
        item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=(BENT, HOOK))
    chosen = parser.parse_args().item
    for item in ([chosen] if chosen else (BENT, HOOK)):
        build(item)

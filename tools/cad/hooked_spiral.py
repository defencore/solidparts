"""Native flat spiral spring with a straight tab and a 180 degree return hook."""
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from hardware import mm
from motion import ROOT, Part, run
from shaped_springs import dimensions

FOLDER = ROOT / 'springs' / 'hooked-spiral-spring'
FIELDS = {
    'StripThickness': ('Strip thickness', 'Radial thickness of the strip. Keep it below the pitch.'),
    'StripWidth': ('Strip width', 'Strip width along the Z axis.'),
    'InnerDiameter': ('Inner diameter', 'Inside diameter at the start of the spiral, excluding the tab.'),
    'OuterDiameter': ('Outer diameter', 'Outside diameter at the end of the spiral, excluding the hook.'),
    'Turns': ('Turns', 'Spiral revolutions. Half-integer values place the hook below the center.'),
    'InnerTabLength': ('Inner tab length', 'Distance from the horizontal centerline down to the tab tip.'),
    'HookGap': ('Hook gap', 'Clear opening between the straight parallel hook legs.'),
    'HookLength': ('Hook length', 'From the outer edge of the 180 degree bend to the free tip.'),
}
ROWS = [
    (.5, 6, 10, 30, 4.5, 4, 2, 7),
    (.2, 2, 4, 12, 3.5, 1.5, .8, 3),
    (.3, 3, 6, 18, 4.5, 2.5, 1.2, 4),
    (.4, 4, 8, 24, 4.5, 3, 1.6, 5),
    (.6, 8, 12, 38, 5.5, 5, 2.5, 9),
    (.8, 10, 16, 48, 5.5, 6, 3, 11),
]


def label(row):
    return ' × '.join(f'{n:g}' for n in row[:4]) + f' mm · {row[4]:g} turns'


def model():
    p = Part()
    for key, expression in dimensions(FIELDS, ROWS[0]).items():
        p.add('parameters.add', name=key, expression=expression, favorite=True,
              unit='' if key == 'Turns' else 'mm', comment=FIELDS[key][1])
    p.add('sketch.create', name='Strip outline', plane='XY')

    def line(*points):
        p.add('sketch.line', points=points, infer=False)

    def arc(start, center, end, clockwise=False):
        p.add('sketch.arc.center_point', start=start, center=center, end=end, clockwise=clockwise)

    def coil(offset):
        # Ease the radial advance at each end so both end fittings meet tangentially.
        u = '(t + t*(1-t)*(2*t-1)/(1+80*t*(1-t)))'
        radius = f'(InnerDiameter/2 + {offset} + (OuterDiameter/2 - InnerDiameter/2 - StripThickness)*{u})'
        p.add('sketch.equation_curve', x=f'{radius} * sin(t * Turns * 360 deg)',
              y=f'{radius} * cos(t * Turns * 360 deg)', start=0, end=1, tolerance=.01)

    def hook(radial, tangent='0 mm'):
        # Local +u follows the last turn, +v points away from the spring center.
        sin, cos = 'sin(Turns * 360 deg)', 'cos(Turns * 360 deg)'
        r = f'(OuterDiameter/2 + {radial})'
        return [f'{r}*{sin} + ({tangent})*{cos}', f'{r}*{cos} - ({tangent})*{sin}']

    coil('StripThickness')
    leg = 'HookLength - HookGap/2 - StripThickness'
    bend = hook('HookGap/2', leg)
    line(hook('0 mm'), hook('0 mm', leg))
    arc('l1.end', bend, hook('HookGap', leg))
    line('a1.end', hook('HookGap'), hook('HookGap + StripThickness'), hook('HookGap + StripThickness', leg))
    arc('l4.end', bend, hook('-StripThickness', leg), clockwise=True)
    line('a2.end', hook('-StripThickness'))
    coil('0 mm')

    # A quarter bend connects the first turn to a straight, downward-facing tab.
    center_y = 'InnerDiameter/2 - 1.5*StripThickness'
    inner, outer = '-1.5*StripThickness', '-2.5*StripThickness'
    arc([0, 'InnerDiameter/2'], [0, center_y], [inner, center_y])
    line('a3.end', [inner, '-InnerTabLength'], [outer, '-InnerTabLength'], [outer, center_y])
    arc('l8.end', [0, center_y], [0, 'InnerDiameter/2 + StripThickness'], clockwise=True)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.extrude', name='Strip width', body_name='Spring', distance='StripWidth')
    p.finish('Spring', '#8c9caf', .26)
    p.add('browser.visibility', items=['Strip outline'], visible=False)
    p.add('config.configure', params=list(FIELDS))
    p.add('config.row', name='Default', rename=label(ROWS[0]))
    for row in ROWS[1:]:
        p.add('config.row', name=label(row), values=dimensions(FIELDS, row))
    return p


def metadata(row):
    t, b, inner, outer, turns, tab, gap, hook = row
    pitch = ((outer - inner) / 2 - t) / turns
    assert pitch > t and hook > gap/2 + t and math.hypot(2.5*t, tab) < inner/2
    options = {FIELDS[k][0]: v for k, v in dimensions(FIELDS, row).items()}
    specs = {'Material': 'Steel', 'Average radial pitch': mm(pitch),
             'Inside hook radius': mm(gap / 2), 'Straight hook leg': mm(hook - gap / 2 - t)}
    seat = {'Axial space': mm(b), 'Center to hook bottom': mm(outer / 2 + gap + t),
            'Tab center offset': mm(2*t)}
    key = 's' + '-'.join(f'{n:g}' for n in row).replace('.', 'p')
    return dict(id=key, options=options, specs=specs, seat=seat)


def verify(path, row, switch):
    doc = read(path)
    assert set(doc['favorites']) == set(FIELDS)
    assert {p['name']: p['expr'] for p in doc['params'] if not p['model']} == dimensions(FIELDS, row)
    t, b, inner, outer, n, tab, gap, hook = row
    edit = (t*.95, b*1.1, inner*.98, outer*1.05, n - .25, tab*.9, gap*1.1, hook*1.1)
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('parameters.change', changes=dimensions(FIELDS, edit))
    p.add('inspect.measure')
    p.add('config.activate', row=label(switch), refuse_failures=True)
    p.add('inspect.measure')
    table, original, result, changed, selected, switched = run(p.steps, '--in', path)
    assert table['active'] == label(row) and table['matches'] and selected['matches'] and not result['errors']
    for report, size in ((original, row), (changed, edit), (switched, switch)):
        t, b, inner, outer, n, tab, gap, hook = size
        body, = report['bodies']
        assert body['closed'] and body['material'] == 'Steel' and not report.get('unmeasured_bodies')
        # Area of the radial band plus the straight runs and exact annular bends.
        length = (math.pi * (inner + outer) / 2 * n + tab + inner/2 - 1.5*t + math.pi*t
                  + 2*(hook - gap/2 - t) + math.pi*(gap + t)/2)
        assert abs(body['volume_mm3'] / (length * t * b) - 1) < .01
        bbox = body['bbox']
        assert abs(bbox['max'][2] - bbox['min'][2] - b) < .01
        # Editing the turn count rotates the hook by one quarter turn from bottom to right.
        reach = bbox['max'][0] if size is edit else -bbox['min'][1]
        assert abs(reach - (outer/2 + gap + t)) < .01


def generate():
    item = FOLDER / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / 'template.sc'
        run(model().steps, '--save', source)
        (root / 'variants').mkdir()
        for i, row in enumerate(ROWS):
            entry = metadata(row)
            path = root / ('model.sc' if not i else f"variants/{entry['id']}.sc")
            p = Part()
            p.add('config.activate', row=label(row), refuse_failures=True)
            run(p.steps, '--in', source, '--save', path)
            doc = read(path)
            doc['name'] = f'{name} {label(row)}'
            doc['configs']['row_identities'] = {
                str(r['id']): int.from_bytes(sha256(f"{name}/{r['name']}".encode()).digest()[:6], 'big')
                for r in doc['configs']['rows']}
            write(path, doc)
            verify(path, row, ROWS[(i + 1) % len(ROWS)])
            lines.append('  - ' + json.dumps(entry, ensure_ascii=False))
            print('Checked', entry['id'], flush=True)
        (FOLDER / 'variants').mkdir(exist_ok=True)
        for file in [root / 'model.sc', *(root / 'variants').glob('*.sc')]:
            (FOLDER / file.relative_to(root)).write_bytes(file.read_bytes())
        item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    generate()

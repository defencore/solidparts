"""Parametric E-type shaft retainers. Run python3 tools/cad/e_clips.py [e-clip|jis-e-clip]."""
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import CATALOG, mm
from motion import Part, run

# Millimetres. DIN 6799 uses the groove diameter as its ring size.
# d2, d3 (maximum envelope), a, s, m, d1 min/max, n min
DIN = [
    (8, 16.3, 6.52, 1, 1.05, 9, 12, 1.8),
    (.8, 2.25, .58, .2, .24, 1, 1.4, .4),
    (1.2, 3.25, 1.01, .3, .34, 1.4, 2, .6),
    (1.5, 4.25, 1.28, .4, .44, 2, 2.5, .8),
    (1.9, 4.8, 1.61, .5, .54, 2.5, 3, 1),
    (2.3, 6.3, 1.94, .6, .64, 3, 4, 1),
    (3.2, 7.3, 2.7, .6, .64, 4, 5, 1),
    (4, 9.3, 3.34, .7, .74, 5, 7, 1.2),
    (5, 11.3, 4.11, .7, .74, 6, 8, 1.2),
    (6, 12.3, 5.26, .7, .74, 7, 9, 1.2),
    (7, 14.3, 5.84, .9, .94, 8, 11, 1.5),
    (9, 18.8, 7.63, 1.1, 1.15, 10, 14, 2),
    (10, 20.4, 8.32, 1.2, 1.25, 11, 15, 2),
    (12, 23.4, 10.45, 1.3, 1.35, 13, 18, 2.5),
    (15, 29.4, 12.61, 1.5, 1.55, 16, 24, 3),
    (19, 37.6, 15.92, 1.75, 1.8, 20, 31, 3.5),
    (24, 44.6, 21.88, 2, 2.05, 25, 38, 4),
    (30, 52.6, 25.8, 2.5, 2.55, 32, 42, 4.5),
]

# JIS B 2804:2010 table 20. d2 differs from d, even on miniature clips.
# d, D, H, t, m, d1 lower/upper, n min, d2, b (approx.)
JIS = [
    (8, 16, 6.9, .8, .9, 9, 12, 1.8, 8.1, 1.8),
    (.8, 2, .7, .2, .3, 1, 1.4, .4, .82, .3),
    (1.2, 3, 1, .3, .4, 1.4, 2, .6, 1.23, .4),
    (1.5, 4, 1.3, .4, .5, 2, 2.5, .8, 1.53, .6),
    (2, 5, 1.7, .4, .5, 2.5, 3.2, 1, 2.05, .7),
    (2.5, 6, 2.1, .4, .5, 3.2, 4, 1, 2.55, .8),
    (3, 7, 2.6, .6, .7, 4, 5, 1, 3.05, .9),
    (4, 9, 3.5, .6, .7, 5, 7, 1.2, 4.05, 1.1),
    (5, 11, 4.3, .6, .7, 6, 8, 1.2, 5.05, 1.2),
    (6, 12, 5.2, .8, .9, 7, 9, 1.2, 6.05, 1.4),
    (7, 14, 6.1, .8, .9, 8, 11, 1.5, 7.1, 1.6),
    (9, 18, 7.8, .8, .9, 10, 14, 2, 9.1, 2),
    (10, 20, 8.7, 1, 1.15, 11, 15, 2, 10.15, 2.2),
    (12, 23, 10.4, 1, 1.15, 13, 18, 2.5, 12.15, 2.4),
    (15, 29, 13, 1.5, 1.65, 16, 24, 3, 15.15, 2.8),
    (19, 37, 16.5, 1.5, 1.65, 20, 31, 3.5, 19.15, 4),
    (24, 44, 20.8, 2, 2.2, 25, 38, 4, 24.15, 5),
]


def dimensions(row):
    size, od, gap, thickness = row[:4]
    web = row[9] if len(row) > 8 else round((od - size) * .22, 3)
    return dict(RingSize=size, Outside=od, Opening=gap, Thickness=thickness, WebWidth=web)


def clip(d, color):
    # The tip lands preserve Opening after rounding the edges. All three bearing
    # arcs lie on the same circle. Two relief arcs leave a continuous outer web.
    p = Part(**d, SeatRadius='RingSize / 2', ReliefRadius='Outside / 2 - WebWidth',
             TipX='sqrt(RingSize^2 - Opening^2) / 2', Land='RingSize * 0.095',
             RimY='Opening / 2 + (Outside - RingSize) * 0.23',
             RimX='sqrt(Outside^2 / 4 - RimY^2)', CornerRadius='RingSize * 0.038')
    p.add('sketch.create', name='Three contact lobes', plane='XY')

    def arc(start, end, clockwise=True):
        p.add('sketch.arc.center_point', center='origin', start=start, end=end, clockwise=clockwise)

    def line(*points):
        p.add('sketch.line', points=points, infer=False)

    def polar(radius, angle):
        return [f'{radius} * cos({angle} deg)', f'{radius} * sin({angle} deg)']

    arc(['RimX', 'RimY'], ['RimX', '-RimY'], clockwise=False)
    line('a1.end', ['TipX + Land', '-Opening / 2'], ['TipX', '-Opening / 2'])
    arc('l2.end', polar('SeatRadius', -94))
    line('a2.end', polar('ReliefRadius', -78))
    arc('l3.end', polar('ReliefRadius', -162))
    line('a3.end', polar('SeatRadius', -161))
    arc('l4.end', polar('SeatRadius', 161))
    line('a4.end', polar('ReliefRadius', 162))
    arc('l5.end', polar('ReliefRadius', 78))
    line('a5.end', polar('SeatRadius', 94))
    arc('l6.end', ['TipX', 'Opening / 2'])
    line('a6.end', ['TipX + Land', 'Opening / 2'], 'a1.start')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.extrude', name='Stamped blank', body_name='E-clip', distance='Thickness')

    # Picks address the default profile only. The native fillet then tracks those
    # edges across every row in Config Table.
    r = d['RingSize'] / 2
    outer = d['Outside'] / 2
    relief = outer - d['WebWidth']
    y = d['Opening'] / 2
    x = math.sqrt(r*r - y*y)
    rim_y = y + (outer - r) * .46
    vertices = [(math.sqrt(outer**2 - rim_y**2), rim_y), (x + r * .19, y), (x, y)]
    for radius, angle in [(r, 94), (relief, 78), (relief, 162), (r, 161)]:
        vertices.append((radius * math.cos(math.radians(angle)), radius * math.sin(math.radians(angle))))
    edges = [[x, s*y, d['Thickness'] / 2] for x, y in vertices for s in [-1, 1]]
    p.add('solid.fillet', name='Rounded tips and reliefs', edges=edges, radius='CornerRadius')
    p.finish('E-clip', color)
    return p


def variant(row):
    size, od, gap, thickness, width, lower, upper, margin, *jis = row
    groove = jis[0] if jis else size
    specs = {'Thickness': mm(thickness), 'Opening': mm(gap),
             'Outside diameter' if jis else 'Maximum outside diameter': mm(od),
             'Material': 'Spring steel'}
    if jis:
        specs['Approximate web width'] = mm(jis[1])
    seat = {'Groove diameter': mm(groove), 'Groove width': mm(width),
            'Shaft range': f'{lower:g}–{upper:g} mm', 'Minimum end margin': mm(margin)}
    return dict(id=f'e{size:g}'.replace('.', 'p'), options={'Ring size': mm(size)}, specs=specs, seat=seat)


def verify(path, table, code, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body='E-clip')
    p.add('config.activate', row=switch, refuse_failures=True)
    p.add('parameters.change', changes={'Thickness': mm(table[switch]['Thickness'] + .05)})
    p.add('inspect.measure')
    selected, model, faces, changed, edit, resized = run(p.steps, '--in', path)
    assert selected['active'] == code and selected['matches'] and len(selected['rows']) == len(table)
    assert changed['matches'] and not edit['errors'], (code, switch, edit)

    for report, dims, delta in [(model, table[code], 0), (resized, table[switch], .05)]:
        assert report['body_count'] == 1 and not report.get('unmeasured_bodies')
        body = report['bodies'][0]
        assert body['closed'] and body['volume_mm3'] > 0
        box = body['bbox']
        assert abs(box['max'][1] - box['min'][1] - dims['Outside']) < .001
        assert abs(box['max'][2] - box['min'][2] - dims['Thickness'] - delta) < .001
    arcs = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
    assert sum(abs(2 * c['radius'] - table[code]['RingSize']) < .001
               and math.hypot(*c['origin'][:2]) < .001 for c in arcs) == 3
    tips = sorted(f['centroid'][1] for f in faces['faces']
                  if f['plane_normal'] and abs(f['plane_normal'][1]) > .99999)
    assert len(tips) == 2 and abs(tips[1] - tips[0] - table[code]['Opening']) < .001, (code, tips)


FAMILIES = {'e-clip': (DIN, '#687d91'), 'jis-e-clip': (JIS, '#454c58')}


def generate(slug):
    rows, color = FAMILIES[slug]
    folder = CATALOG / 'retaining-rings' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name, standard = [s.split(': ', 1)[1] for s in header.splitlines()[:2]]
    table = {f'E{row[0]:g}': dimensions(row) for row in rows}
    assert len(table) == len(rows)
    with TemporaryDirectory() as temp:
        work = Path(temp)
        doc = template(clip(dimensions(rows[0]), color), f'{name} {standard}', table, work)
        notes = {
            'RingSize': 'Nominal diameter across the three contact arcs. Select a row in Config Table first.',
            'Outside': 'Diameter of the outer arc. DIN 6799 uses the maximum envelope.',
            'Opening': 'Narrowest gap between tips. Keep this smaller than RingSize.',
            'Thickness': 'Stock thickness along Z. Allow clearance in the shaft groove.',
            'WebWidth': 'Approximate radial material width outside the two relief arcs.',
        }
        for param in doc['params']:
            if param['name'] in notes:
                param['comment'] = notes[param['name']]
        codes = list(table)
        paths = []
        variants = [variant(row) for row in rows]
        for i, code in enumerate(codes):
            path = work / (variants[i]['id'] + '.sc')
            activate(doc, code, table[code], path)
            verify(path, table, code, codes[i-1])
            paths.append(path)
        (folder / 'variants').mkdir(exist_ok=True)
        for i, path in enumerate(paths):
            path.replace(folder / ('variants/' + path.name if i else 'model.sc'))
    item.write_text(header + '\nvariants:\n' + ''.join(
        '  - ' + json.dumps(v, ensure_ascii=False) + '\n' for v in variants))
    print(f'{slug}: {len(rows)} clip sizes verified', flush=True)


if __name__ == '__main__':
    for slug in sys.argv[1:] or FAMILIES:
        generate(slug)

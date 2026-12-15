"""Build installed DIN 471 and DIN 472 rings with editable native size tables."""
from pathlib import Path
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import mm
from motion import ROOT, Part, run

FOLDER = ROOT.parent / 'fastening' / 'retaining-rings'

# Normal series, selected sizes from SEEGER-ORBIS data charts 10 (A) and 11 (J).
# Values in mm: nominal d1, thickness s, groove d2, width m, lug a max,
# approximate band b and minimum plier opening d5. The model is installed at d2.
EXTERNAL = [
    (3, 0.4, 2.8, 0.5, 1.9, 0.8, 1),
    (4, 0.4, 3.8, 0.5, 2.2, 0.9, 1),
    (5, 0.6, 4.8, 0.7, 2.5, 1.1, 1),
    (6, 0.7, 5.7, 0.8, 2.7, 1.3, 1.2),
    (7, 0.8, 6.7, 0.9, 3.1, 1.4, 1.2),
    (8, 0.8, 7.6, 0.9, 3.2, 1.5, 1.2),
    (9, 1, 8.6, 1.1, 3.3, 1.7, 1.2),
    (10, 1, 9.6, 1.1, 3.3, 1.8, 1.5),
    (11, 1, 10.5, 1.1, 3.3, 1.8, 1.5),
    (12, 1, 11.5, 1.1, 3.3, 1.8, 1.7),
    (13, 1, 12.4, 1.1, 3.4, 2, 1.7),
    (14, 1, 13.4, 1.1, 3.5, 2.1, 1.7),
    (15, 1, 14.3, 1.1, 3.6, 2.2, 1.7),
    (16, 1, 15.2, 1.1, 3.7, 2.2, 1.7),
    (17, 1, 16.2, 1.1, 3.8, 2.3, 1.7),
    (18, 1.2, 17, 1.3, 3.9, 2.4, 2),
    (19, 1.2, 18, 1.3, 3.9, 2.5, 2),
    (20, 1.2, 19, 1.3, 4, 2.6, 2),
    (22, 1.2, 21, 1.3, 4.2, 2.8, 2),
    (24, 1.2, 22.9, 1.3, 4.4, 3, 2),
    (25, 1.2, 23.9, 1.3, 4.4, 3, 2),
    (26, 1.2, 24.9, 1.3, 4.5, 3.1, 2),
    (28, 1.5, 26.6, 1.6, 4.7, 3.2, 2),
    (30, 1.5, 28.6, 1.6, 5, 3.5, 2),
    (32, 1.5, 30.3, 1.6, 5.2, 3.6, 2.5),
    (35, 1.5, 33, 1.6, 5.6, 3.9, 2.5),
    (37, 1.75, 35, 1.85, 5.7, 4.1, 2.5),
    (38, 1.75, 36, 1.85, 5.8, 4.2, 2.5),
    (40, 1.75, 37.5, 1.85, 6, 4.4, 2.5),
    (42, 1.75, 39.5, 1.85, 6.5, 4.5, 2.5),
    (45, 1.75, 42.5, 1.85, 6.7, 4.7, 2.5),
    (47, 1.75, 44.5, 1.85, 6.8, 4.9, 2.5),
    (48, 1.75, 45.5, 1.85, 6.9, 5, 2.5),
    (50, 2, 47, 2.15, 6.9, 5.1, 2.5),
    (52, 2, 49, 2.15, 7, 5.2, 2.5),
    (55, 2, 52, 2.15, 7.2, 5.4, 2.5),
    (60, 2, 57, 2.15, 7.4, 5.8, 2.5),
    (62, 2, 59, 2.15, 7.5, 6, 2.5),
    (65, 2.5, 62, 2.65, 7.8, 6.3, 3),
    (68, 2.5, 65, 2.65, 8, 6.5, 3),
    (70, 2.5, 67, 2.65, 8.1, 6.6, 3),
    (72, 2.5, 69, 2.65, 8.2, 6.8, 3),
    (75, 2.5, 72, 2.65, 8.4, 7, 3),
    (80, 2.5, 76.5, 2.65, 8.6, 7.4, 3),
    (85, 3, 81.5, 3.15, 8.7, 7.8, 3.5),
    (90, 3, 86.5, 3.15, 8.8, 8.2, 3.5),
    (95, 3, 91.5, 3.15, 9.4, 8.6, 3.5),
    (100, 3, 96.5, 3.15, 9.6, 9, 3.5),
    (110, 4, 106, 4.15, 10.1, 9.6, 3.5),
    (120, 4, 116, 4.15, 11, 10.2, 3.5),
    (125, 4, 121, 4.15, 11.4, 10.4, 4),
    (130, 4, 126, 4.15, 11.6, 10.7, 4),
    (140, 4, 136, 4.15, 12, 11.2, 4),
]
INTERNAL = [
    (8, 0.8, 8.4, 0.9, 2.4, 1.1, 1),
    (9, 0.8, 9.4, 0.9, 2.5, 1.3, 1),
    (10, 1, 10.4, 1.1, 3.2, 1.4, 1.2),
    (11, 1, 11.4, 1.1, 3.3, 1.5, 1.2),
    (12, 1, 12.5, 1.1, 3.4, 1.7, 1.5),
    (13, 1, 13.6, 1.1, 3.6, 1.8, 1.5),
    (14, 1, 14.6, 1.1, 3.7, 1.8, 1.7),
    (15, 1, 15.7, 1.1, 3.7, 2, 1.7),
    (16, 1, 16.8, 1.1, 3.8, 2, 1.7),
    (17, 1, 17.8, 1.1, 3.9, 2.1, 1.7),
    (18, 1, 19, 1.1, 4.1, 2.2, 2),
    (19, 1, 20, 1.1, 4.1, 2.2, 2),
    (20, 1, 21, 1.1, 4.1, 2.3, 2),
    (22, 1, 23, 1.1, 4.2, 2.5, 2),
    (24, 1.2, 25.2, 1.3, 4.3, 2.6, 2),
    (25, 1.2, 26.2, 1.3, 4.5, 2.7, 2),
    (26, 1.2, 27.2, 1.3, 4.7, 2.8, 2),
    (28, 1.2, 29.4, 1.3, 4.8, 2.9, 2),
    (30, 1.2, 31.4, 1.3, 4.8, 3, 2),
    (32, 1.2, 33.7, 1.3, 5.4, 3.2, 2.5),
    (35, 1.5, 37, 1.6, 5.4, 3.4, 2.5),
    (37, 1.5, 39, 1.6, 5.5, 3.6, 2.5),
    (38, 1.5, 40, 1.6, 5.5, 3.7, 2.5),
    (40, 1.75, 42.5, 1.85, 5.8, 3.9, 2.5),
    (42, 1.75, 44.5, 1.85, 5.9, 4.1, 2.5),
    (45, 1.75, 47.5, 1.85, 6.2, 4.3, 2.5),
    (47, 1.75, 49.5, 1.85, 6.4, 4.4, 2.5),
    (48, 1.75, 50.5, 1.85, 6.4, 4.5, 2.5),
    (50, 2, 53, 2.15, 6.5, 4.6, 2.5),
    (52, 2, 55, 2.15, 6.7, 4.7, 2.5),
    (55, 2, 58, 2.15, 6.8, 5, 2.5),
    (60, 2, 63, 2.15, 7.3, 5.4, 2.5),
    (62, 2, 65, 2.15, 7.3, 5.5, 2.5),
    (65, 2.5, 68, 2.65, 7.6, 5.8, 3),
    (68, 2.5, 71, 2.65, 7.8, 6.1, 3),
    (70, 2.5, 73, 2.65, 7.8, 6.2, 3),
    (72, 2.5, 75, 2.65, 7.8, 6.4, 3),
    (75, 2.5, 78, 2.65, 7.8, 6.6, 3),
    (80, 2.5, 83.5, 2.65, 8.5, 7, 3),
    (85, 3, 88.5, 3.15, 8.6, 7.2, 3.5),
    (90, 3, 93.5, 3.15, 8.6, 7.6, 3.5),
    (95, 3, 98.5, 3.15, 8.8, 8.1, 3.5),
    (100, 3, 103.5, 3.15, 9.2, 8.4, 3.5),
    (110, 4, 114, 4.15, 10.4, 9, 3.5),
    (120, 4, 124, 4.15, 11, 9.7, 3.5),
    (125, 4, 129, 4.15, 11, 10, 4),
    (130, 4, 134, 4.15, 11, 10.2, 4),
    (140, 4, 144, 4.15, 11.2, 10.7, 4),
]


def ring(internal, dims):
    p = Part(**dims)
    notes = {
        'ShaftDiameter': 'Nominal shaft. Change the Config Table row to resize the complete ring.',
        'BoreDiameter': 'Nominal housing bore. Change the Config Table row to resize the complete ring.',
        'Thickness': 'Axial thickness of the ring. Keep it below GrooveWidth.',
        'GrooveDiameter': 'Mounted contact diameter at the bottom of the groove.',
        'GrooveWidth': 'Axial groove width. The ring is centered between its faces.',
        'LugHeight': 'Maximum radial depth of a lug. Rounded ears are approximate.',
        'BandWidth': 'Approximate width of the band opposite the opening.',
        'PlierHole': 'Diameter of the two modeled plier holes.',
    }
    for step in p.steps:
        param = step['params']
        param['comment'] = notes[param['name']]
    # The seat stays circular and concentric. Only the opposite outline is
    # eccentric, so the strip grows wider away from the ears.
    clearance = 'GrooveDiameter - BoreDiameter' if internal else 'ShaftDiameter - GrooveDiameter'
    gap = '3.25 * GrooveStep' if internal else '0.7 * PlierHole + 1.5 * GrooveStep'
    for name, expression in {
        'GrooveStep': clearance,
        'FrontFace': '(GrooveWidth - Thickness) / 2',
        'Eccentricity': 'BandWidth * 0.14' if internal else 'BandWidth * 0.2',
        'Opening': gap,
        'LugRadius': 'LugHeight * 0.49',
        'LugCircle': 'GrooveDiameter / 2 ' + ('-' if internal else '+') + ' LugHeight / 2',
        'LugOffset': f'Opening / 2 + {0.35 if internal else 0.42} * LugHeight',
        'LugY': '-sqrt(LugCircle * LugCircle - LugOffset * LugOffset)',
    }.items():
        p.add('parameters.add', name=name, expression=expression)
    body = 'Internal circlip' if internal else 'External circlip'
    if internal:
        p.cylinder('Bore groove seat', 'GrooveDiameter', 'Thickness', 'FrontFace', body_name=body)
        bore = 'GrooveDiameter - 2 * (BandWidth - Eccentricity)'
        offset = '-Eccentricity'
    else:
        p.add('solid.cylinder', name='Eccentric outer rim', diameter='GrooveDiameter + 2 * (BandWidth - Eccentricity)',
              height='Thickness', base=[0, 'Eccentricity', 'FrontFace'], body_name=body)
        bore = 'GrooveDiameter'
        offset = 0
    through = 'Thickness + 2 mm'
    start = 'FrontFace - 1 mm'
    p.add('solid.cylinder', name='Eccentric relief' if internal else 'Shaft groove seat',
          operation='cut', diameter=bore, base=[0, offset, start], height=through)
    for side, x in [('Left', '-LugOffset'), ('Right', 'LugOffset')]:
        p.add('solid.cylinder', name=side+' ear', operation='join', diameter='LugRadius * 2',
              height='Thickness', base=[x, 'LugY', 'FrontFace'])
        p.add('solid.cylinder', name=side+' plier hole', operation='cut', diameter='PlierHole',
              height=through, base=[x, 'LugY', start])
    p.add('solid.box', name='Installation gap', operation='cut', length='Opening',
          width='GrooveDiameter + LugHeight * 2', height=through,
          corner=['-Opening / 2', '-GrooveDiameter - LugHeight * 2', start])
    p.add('material.create', name='Spring steel', density_g_cm3=7.85, color='#707b87')
    p.finish(body, '#707b87', material='Spring steel')
    return p


def sizes(internal):
    keys = ['BoreDiameter' if internal else 'ShaftDiameter', 'Thickness', 'GrooveDiameter',
            'GrooveWidth', 'LugHeight', 'BandWidth', 'PlierHole']
    rows = INTERNAL if internal else EXTERNAL
    return {mm(row[0]): dict(zip(keys, row, strict=True)) for row in sorted(rows, key=lambda row: row[0] != 20)}



def verify(path, table, code, body):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body=body)
    if code == '20 mm':
        for target in (list(table)[1], list(table)[-1]):
            p.add('config.activate', row=target, refuse_failures=True)
            p.add('inspect.measure')
        p.add('parameters.change', changes={'Thickness': '3.9 mm'})
        p.add('inspect.measure')
    cfg, report, faces, *extra = run(p.steps, '--in', path)
    assert cfg['active'] == code and cfg['matches'] and len(cfg['rows']) == len(table)
    dims = table[code]

    def check(measured, size):
        assert measured['body_count'] == 1
        ring_body = measured['bodies'][0]
        assert ring_body['closed'] and ring_body['material'] == 'Spring steel'
        assert ring_body['face_types']['plane'] == 4, ring_body
        bounds = ring_body['bbox']
        low, high = bounds['min'][2], bounds['max'][2]
        assert abs(high-low - size['Thickness']) < .0001
        assert abs(high+low - size['GrooveWidth']) < .0001

    check(report, dims)
    cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
    assert any(abs(2*c['radius']-dims['GrooveDiameter']) < .0001 and
               max(map(abs, c['origin'][:2])) < .0001 for c in cylinders)
    holes = {round(c['origin'][0], 5) for c in cylinders if abs(2*c['radius']-dims['PlierHole']) < .0001}
    assert len(holes) == 2 and sum(holes) == 0, holes
    if extra:
        small, large, edit = extra[1::2]
        check(small, table[list(table)[1]])
        check(large, table[list(table)[-1]])
        check(edit, dict(table[list(table)[-1]], Thickness=3.9))


def generate(internal):
    slug = 'internal-circlip' if internal else 'external-circlip'
    body = 'Internal circlip' if internal else 'External circlip'
    standard = 'DIN 472' if internal else 'DIN 471'
    option = 'Bore diameter' if internal else 'Shaft diameter'
    directory = FOLDER / slug
    (directory / 'variants').mkdir(parents=True, exist_ok=True)
    item = directory / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    table = sizes(internal)
    with TemporaryDirectory() as tmp:
        data = template(ring(internal, table['20 mm']), f'{body} {standard}', table, Path(tmp))
        checked = Path(tmp) / 'candidate.sc'
        for code, dims in table.items():
            nominal, thickness, groove, width, lug, band, hole = dims.values()
            key = f'd{nominal}'
            filename = 'model.sc' if nominal == 20 else f'variants/{key}.sc'
            activate(data, code, dims, checked)
            verify(checked, table, code, body)
            (directory / filename).write_bytes(checked.read_bytes())
            rows.append(f"""  - id: {key}
    options:
      {option}: {code}
    specs:
      Thickness: {mm(thickness)}
      Band width (approx.): {mm(band)}
      Lug height (max.): {mm(lug)}
      Plier hole: {mm(hole)}
      Material: Spring steel
    seat:
      Groove diameter: {mm(groove)}
      Groove width: {mm(width)}
      Groove depth: {mm(abs(groove - nominal) / 2)}
      Axial clearance: {mm(width - thickness)}""")
    item.write_text('\n'.join(rows) + '\n')
    print('Verified', standard, len(table), 'sizes', flush=True)


if __name__ == '__main__':
    for internal in (False, True):
        generate(internal)

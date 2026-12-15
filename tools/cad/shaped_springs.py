"""Build and verify native equation-driven conical and flat spiral springs."""
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from hardware import mm, profile
from motion import ROOT, Part, run


# Custom layout dimensions in mm, with unitless turns. First size opens by default.
CONICAL = {
    'WireDiameter': ('Wire diameter', 'Diameter of the round wire. Keep the coils clear at free length.'),
    'LargeDiameter': ('Large diameter', 'Mean coil diameter at the base, measured at the wire centerline.'),
    'SmallDiameter': ('Small diameter', 'Mean coil diameter at the tip. Keep it above the wire diameter.'),
    'FreeLength': ('Free length', 'Nominal overall unloaded length along Z, including the wire ends.'),
    'Turns': ('Turns', 'Number of revolutions from the base to the tip, including fractional turns.'),
}
SPIRAL = {
    'StripThickness': ('Strip thickness', 'Radial thickness. Keep this below the radial pitch.'),
    'StripWidth': ('Strip width', 'Axial width of the flat strip along Z.'),
    'InnerDiameter': ('Inner diameter', 'Nominal diameter inside the first turn.'),
    'OuterDiameter': ('Outer diameter', 'Nominal diameter over the last turn.'),
    'Turns': ('Turns', 'Number of revolutions from the inner to the outer end, including fractional turns.'),
}
SIZES = {
    'conical-spring': (CONICAL, [
        (1.6, 20, 10, 24, 5), (.5, 6, 3, 8, 4), (.8, 10, 5, 12, 4.5),
        (1.2, 16, 8, 18, 5), (2, 30, 14, 32, 6), (2.5, 36, 18, 40, 6), (3, 44, 24, 52, 7),
    ]),
    'spiral-spring': (SPIRAL, [
        (.5, 6, 10, 30, 5), (.2, 2, 4, 12, 4), (.3, 3, 6, 18, 4.5),
        (.4, 4, 8, 24, 5), (.6, 8, 12, 38, 6), (.8, 10, 16, 48, 6), (1, 12, 20, 60, 7),
    ]),
}


def dimensions(fields, row):
    return {key: f'{n:g}' if key == 'Turns' else mm(n) for key, n in zip(fields, row, strict=True)}


def label(row):
    return ' × '.join(f'{n:g}' for n in row[:-1]) + f' mm · {row[-1]:g} turns'


def spring(fields, rows):
    conical = fields is CONICAL
    part = Part()
    for key, value in dimensions(fields, rows[0]).items():
        part.add('parameters.add', name=key, expression=value, favorite=True,
                 unit='' if key == 'Turns' else 'mm', comment=fields[key][1])
    # Both paths use a dimensionless t from 0 to 1. The native equation curve
    # resamples when the user changes a parameter or switches table rows.
    part.add('sketch.create', name='Spring path', plane='XY')
    if conical:
        part.add('sketch.options', sketch_3d=True)
        radius = '(LargeDiameter + (SmallDiameter - LargeDiameter) * t) / 2'
        rise = dict(z='WireDiameter / 2 + (FreeLength - WireDiameter) * t')
    else:
        radius = '(InnerDiameter + StripThickness + (OuterDiameter - InnerDiameter - 2 * StripThickness) * t) / 2'
        rise = {}
    angle = 't * Turns * 360 deg'
    part.add('sketch.equation_curve', x=f'{radius} * cos({angle})', y=f'{radius} * sin({angle})',
             start=0, end=1, tolerance=.03, **rise)
    part.add('sketch.solve')
    part.add('sketch.finish')
    if conical:
        part.add('sketch.create', name='Wire', plane='XZ')
        part.add('sketch.circle.center', center=['LargeDiameter/2', '-WireDiameter/2'], diameter='WireDiameter')
        part.add('sketch.solve')
        part.add('sketch.finish')
        part.add('solid.sweep', name='Conical helix', body_name='Spring', sketch='Wire',
                 path_sketch='Spring path', path=['w1'], orientation=[0, 0, 1])
    else:
        inner, outer = 'InnerDiameter/2', 'InnerDiameter/2 + StripThickness'
        part.steps.extend(profile('Strip', [[inner, '0'], [outer, '0'],
                                            [outer, '-StripWidth'], [inner, '-StripWidth']]))
        part.add('solid.sweep', name='Flat spiral', body_name='Spring', sketch='Strip',
                 path_sketch='Spring path', path=['s1'])
    part.finish('Spring', '#8c9caf', .26)
    part.add('browser.visibility', items=['Spring path', 'Wire' if conical else 'Strip'], visible=False)
    part.add('config.configure', params=list(fields))
    part.add('config.row', name='Default', rename=label(rows[0]))
    for row in rows[1:]:
        part.add('config.row', name=label(row), values=dimensions(fields, row))
    return part


def metadata(fields, row):
    a, b, c, d, turns = row
    options = {fields[k][0]: v for k, v in dimensions(fields, row).items()}
    if fields is CONICAL:
        pitch = (d - a) / turns
        assert b > c > a and pitch > a
        specs = {'Axial pitch': mm(pitch), 'Ends': 'Plain open'}
        seat = {'Base outside diameter': mm(b + a), 'Tip inside diameter': mm(c - a)}
    else:
        pitch = ((d - c) / 2 - a) / turns
        assert d > c > 0 and pitch > a
        specs = {'Radial pitch': mm(pitch), 'Turn clearance': mm(pitch - a)}
        seat = {'Inside diameter': mm(c), 'Outside diameter': mm(d), 'Axial space': mm(b)}
    key = 's' + '-'.join(f'{n:g}' for n in row).replace('.', 'p')
    return dict(id=key, options=options, specs=dict(Material='Steel', **specs), seat=seat)


def verify(path, fields, row, switch):
    doc = read(path)
    assert set(doc['favorites']) == set(fields)
    assert {p['name']: p['expr'] for p in doc['params'] if not p['model']} == dimensions(fields, row)
    a, b, c, d, n = row
    edit = (a * .95, b * 1.05, c * .98, d * 1.05, n + .25)
    query = Part()
    query.add('config.table')
    query.add('inspect.measure')
    query.add('parameters.change', changes=dimensions(fields, edit))
    query.add('inspect.measure')
    query.add('config.activate', row=label(switch), refuse_failures=True)
    query.add('inspect.measure')
    table, original, result, changed, selected, switched = run(query.steps, '--in', path)
    assert table['active'] == label(row) and table['matches'] and selected['matches'] and not result['errors']
    for report, size in ((original, row), (changed, edit), (switched, switch)):
        a, b, c, d, n = size
        body, = report['bodies']
        assert body['closed'] and body['material'] == 'Steel' and not report.get('unmeasured_bodies')
        if fields is CONICAL:
            axial = d
            nominal_volume = math.pi * a**2 / 4 * math.pi * (b + c) / 2 * n
        else:
            axial = b
            nominal_volume = a * b * math.pi * (c + d) / 2 * n
        assert abs(body['bbox']['max'][2] - body['bbox']['min'][2] - axial) < .04, (path, size, body['bbox'])
        assert abs(body['volume_mm3'] / nominal_volume - 1) < .035, (path, size, body['volume_mm3'])


def generate(slug, fields, rows):
    folder = ROOT / 'springs' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / 'template.sc'
        run(spring(fields, rows).steps, '--save', source)
        (root / 'variants').mkdir()
        for i, row in enumerate(rows):
            entry = metadata(fields, row)
            path = root / ('model.sc' if not i else f"variants/{entry['id']}.sc")
            activate = Part()
            activate.add('config.activate', row=label(row), refuse_failures=True)
            run(activate.steps, '--in', source, '--save', path)
            doc = read(path)
            doc['name'] = f'{name} {label(row)}'
            doc['configs']['row_identities'] = {
                str(r['id']): int.from_bytes(sha256(f"{name}/{r['name']}".encode()).digest()[:6], 'big')
                for r in doc['configs']['rows']}
            write(path, doc)
            verify(path, fields, row, rows[0 if i else -1])
            lines.append('  - ' + json.dumps(entry, ensure_ascii=False))
            print('Checked', slug, entry['id'], flush=True)
        (folder / 'variants').mkdir(exist_ok=True)
        for file in [root / 'model.sc', *(root / 'variants').glob('*.sc')]:
            (folder / file.relative_to(root)).write_bytes(file.read_bytes())
        item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    for slug, (fields, rows) in SIZES.items():
        generate(slug, fields, rows)

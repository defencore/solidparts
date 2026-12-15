"""Generate editable metric shafts and keys from nominal dimensions."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from bearing_series import activate, template
from hardware import hexagon, mm, obround_profile
from motion import CLI, ROOT, Part, compact_model, run


DIAMETERS = (3, 4, 5, 6, 8, 10, 12, 14, 15, 16, 18, 20, 22, 25, 30)
# Shaft groove width and radial depth, in mm.
KEYWAYS = {
    6: (2, 1.2), 8: (2, 1.2), 10: (3, 1.8), 12: (4, 2.5),
    14: (5, 3), 15: (5, 3), 16: (5, 3), 18: (6, 3.5),
    20: (6, 3.5), 22: (6, 3.5), 25: (8, 4), 30: (8, 4),
}
SHAFT_DEFAULTS = {'round-shaft': (12, 50), 'd-shaft': (8, 50), 'keyed-shaft': (22, 200),
                  'hex-shaft': (8, 50)}
SHAFT_NOTES = {
    'Diameter': 'Nominal stock diameter. Change the profile dimensions with it or choose a table row.',
    'Length': 'Distance along +X from the origin to the opposite end.',
    'KeyWidth': 'Width of the parallel key and the shaft groove.',
    'KeyDepth': 'Radial depth from the nominal outside diameter to the groove floor.',
    'FlatDepth': 'Depth from the round surface to the flat. Presets use 15% of Diameter.',
}


def shaft_table(slug):
    diameters = KEYWAYS if slug == 'keyed-shaft' else DIAMETERS
    if slug == 'round-shaft':
        diameters = sorted((*DIAMETERS, 17))  # KP003 and KFL003 journals
    default = SHAFT_DEFAULTS[slug]
    sizes = [(d, length) for d in diameters for length in (50, 100, 200)]
    sizes.remove(default)
    sizes.insert(0, default)
    # Keep the original 300 mm shaft URLs as well as the shorter sizes.
    if slug == 'keyed-shaft':
        sizes.extend([(10, 300), (12, 300)])
    table = {}
    for diameter, length in sizes:
        dims = dict(Diameter=diameter, Length=length)
        if slug == 'd-shaft':
            dims['FlatDepth'] = diameter * .15
        elif slug == 'keyed-shaft':
            dims['KeyWidth'], dims['KeyDepth'] = KEYWAYS[diameter]
        table[f'd{diameter}-{length}'] = dims
    return table


def shaft(dims, *, hex_profile=False):
    p = Part(**dims, EdgeBreak='Diameter / 40')
    radius = dims['Diameter']/2
    ends = (0, dims['Length'])
    if hex_profile:
        section = hexagon('Hexagonal section', 'Diameter')
        section[0]['params']['plane'] = 'YZ'
        p.steps.extend(section)
        p.add('solid.extrude', name='Hexagonal stock', body_name='Shaft', distance='Length')
        angles = [math.radians(a) for a in range(30, 360, 60)]
        rims = [[x, radius*math.cos(a), radius*math.sin(a)] for x in ends for a in angles]
    else:
        p.add('solid.cylinder', name='Shaft stock', body_name='Shaft', axis='X',
              base=[0, 0, 0], diameter='Diameter', height='Length')
        rims = [[x, 0, -radius] for x in ends]
    p.add('solid.chamfer', name='Lead-ins', distance='EdgeBreak', edges=rims)
    if 'KeyWidth' in dims:
        p.add('solid.box', name='Full-length keyway', operation='cut', length='Length + 2 mm',
              width='KeyWidth', height='KeyDepth + 1 mm', corner=[-1, '-KeyWidth/2', 'Diameter/2 - KeyDepth'])
    if 'FlatDepth' in dims:
        p.add('solid.box', name='Drive flat', operation='cut', length='Length + 2 mm',
              width='Diameter + 2 mm', height='FlatDepth + 1 mm',
              corner=[-1, '-Diameter/2 - 1 mm', 'Diameter/2 - FlatDepth'])
    p.finish('Shaft', '#9ca9b6')
    return p


def shaft_variant(key, dims, *, hex_profile=False):
    diameter, length = dims['Diameter'], dims['Length']
    specs = {'Material': 'Carbon steel'}
    seat = {'Nominal bore': mm(diameter)}
    if hex_profile:
        specs['Across corners'] = mm(2 * diameter / math.sqrt(3))
        seat = {'Bore across flats': mm(diameter), 'Flat direction': '±Z'}
    if 'KeyWidth' in dims:
        specs.update({'Keyway width': mm(dims['KeyWidth']), 'Keyway depth': mm(dims['KeyDepth'])})
        seat.update({'Keyway length': mm(length), 'Keyway direction': '+Z'})
    if 'FlatDepth' in dims:
        specs.update({'Flat depth': mm(dims['FlatDepth']), 'Across flat': mm(diameter - dims['FlatDepth'])})
        seat.update({'Flat length': mm(length), 'Flat direction': '+Z'})
    return dict(id=key, options={'Diameter': mm(diameter), 'Length': mm(length)}, specs=specs, seat=seat)


def verify_shaft(path, key, table, switch, *, hex_profile=False):
    dims = table[key]
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('model.faces', body='Shaft')
    p.add('parameters.change', changes={'Length': mm(dims['Length'] + 1)})
    p.add('inspect.measure')
    p.add('model.faces', body='Shaft')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('model.faces', body='Shaft')
    active, initial, faces, edit, resized, edited_faces, *changed = run(p.steps, '--in', path)
    assert active['active'] == key and active['matches'] and len(active['rows']) == len(table)
    assert not edit['errors']

    def check(values, report, surfaces):
        body, = report['bodies']
        assert body['closed'] and body['material'] == 'Steel' and body['volume_mm3'] > 0
        radius, length = values['Diameter']/2, values['Length']
        top = radius
        planes = [f for f in surfaces['faces'] if f['surface_type'] == 'plane']
        if 'KeyWidth' in values:
            width, depth = values['KeyWidth'], values['KeyDepth']
            top = math.sqrt(radius**2 - (width/2)**2)
            assert any(abs(f['centroid'][2] - (radius-depth)) < .001 and
                       abs(f['area'] - length*width) < .001 for f in planes)
            for side in (-width/2, width/2):
                assert any(abs(f['centroid'][1] - side) < .001 for f in planes)
        if 'FlatDepth' in values:
            top = radius - values['FlatDepth']
            assert any(abs(f['centroid'][2] - top) < .001 for f in planes)
        half_width = radius
        if hex_profile:
            half_width = 2 * radius / math.sqrt(3)
            flats = [f for f in planes if abs(f['plane_normal'][0]) < .001]
            assert len(flats) == 6
            for f in flats:
                assert abs(math.hypot(*f['centroid'][1:]) - radius) < .001
            for z in (-radius, radius):
                assert any(abs(f['centroid'][2] - z) < .001 for f in flats)
        expected = [0, -half_width, -radius, length, half_width, top]
        actual = body['bbox']['min'] + body['bbox']['max']
        assert all(abs(a-b) < .001 for a, b in zip(actual, expected, strict=True)), (key, actual, expected)

    check(dims, initial, faces)
    check(dict(dims, Length=dims['Length']+1), resized, edited_faces)
    if switch:
        activated, measure, planes = changed
        assert activated['matches']
        check(table[switch], measure, planes)


def generate_shafts(slug):
    folder = ROOT / 'shaft-hardware' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    lines = [header, 'variants:']
    table = shaft_table(slug)
    first, last = next(iter(table)), next(reversed(table))
    hex_profile = slug == 'hex-shaft'
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        part = shaft(table[first], hex_profile=hex_profile)
        doc = template(part, header.splitlines()[0].removeprefix('name: '), table, root)
        for parameter in doc['params']:
            if hex_profile and parameter['name'] == 'Diameter':
                parameter['comment'] = 'Width across opposite flats. Match the hex bore across flats.'
            elif parameter['name'] in SHAFT_NOTES:
                parameter['comment'] = SHAFT_NOTES[parameter['name']]
        paths = []
        for key, dims in table.items():
            path = root / ('model.sc' if key == first else f'variants/{key}.sc')
            path.parent.mkdir(exist_ok=True)
            activate(doc, key, dims, path)
            other = last if key == first else first if key == last else None
            verify_shaft(path, key, table, other, hex_profile=hex_profile)
            paths.append(path)
            lines.append('  - ' + json.dumps(shaft_variant(key, dims, hex_profile=hex_profile), ensure_ascii=False))
        (folder / 'variants').mkdir(exist_ok=True)
        for path in paths:
            shutil.copyfile(path, folder / path.relative_to(root))
        item.write_text('\n'.join(lines) + '\n')
    print(f'Checked {len(table)} sizes of {slug}', flush=True)


def rounded_key(width, length):
    p = Part(Width=width, Length=length, Height='Width', EdgeBreak='Width / 20')
    p.steps.extend(obround_profile('Parallel key plan', '(Width-Length)/2', '(Length-Width)/2', 'Width'))
    p.add('solid.extrude', name='Key blank', body_name='Parallel key', distance='Height')
    p.add('solid.chamfer', name='Break both rims', distance='EdgeBreak',
          edges=[[0, width/2, z] for z in (0, width)])
    p.finish('Parallel key', '#8798a7')
    return p, f'w{width}-{length}', {'Width': width, 'Length': length}, {
        'Height': width, 'End radius': width/2}, {'Nominal slot width': width, 'End center spacing': length-width}


def woodruff_key(width, diameter, height):
    p = Part(Width=width, KeywayDiameter=diameter, Height=height, EdgeBreak='Width / 30')
    p.add('solid.cylinder', name='Circular blank', body_name='Woodruff key', axis='Y',
          base=[0, '-Width/2', 'KeywayDiameter/2'], diameter='KeywayDiameter', height='Width')
    p.add('solid.box', name='Mill upper flat', operation='cut', length='KeywayDiameter + 2 mm',
          width='Width + 2 mm', height='KeywayDiameter',
          corner=['-KeywayDiameter/2 - 1 mm', '-Width/2 - 1 mm', 'Height'])
    p.add('solid.chamfer', name='Break side edges', distance='EdgeBreak',
          edges=[[0, y, z] for y in (-width/2, width/2) for z in (0, height)])
    p.finish('Woodruff key', '#81909e')
    chord = 2 * math.sqrt(height * (diameter-height))
    return p, f'w{width}-d{diameter}', {'Width': width, 'Keyway diameter': diameter}, {
        'Height': height, 'Modeled chord': round(chord, 3)}, {'Seat radius': diameter/2, 'Pocket width': width}


# Dimensions in millimeters. The first size in each family is the default.
FAMILIES = {
    'rounded-key': (rounded_key, [(6, 22), (3, 20), (4, 18), (5, 22), (6, 32)]),
    'woodruff-key': (woodruff_key, [
        (5, 19, 7.5), (3, 10, 3.7), (3, 13, 5), (4, 16, 6.5), (6, 25, 10)]),
}


def verify(model, build, values, delta):
    edit = 'Width' if build is woodruff_key else 'Length'
    args = ['--param', f'{edit}={values[0 if edit == "Width" else 1] + delta} mm'] if delta else []
    report = json.loads(subprocess.check_output([CLI, 'eval', model, *args]))
    body, = report['bodies']
    assert body['closed'] and body['material'] == 'Steel' and body['volume_mm3'] > 0
    assert all(not step['error'] and not step['warning'] for step in report['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    if build is rounded_key:
        width, length = values
        half = (length + delta) / 2
        expected = [-half, -width/2, 0, half, width/2, width]
        assert body['face_types']['cylinder'] == 2
    else:
        width, diameter, height = values
        width += delta
        half = math.sqrt(height * (diameter-height))
        expected = [-half, -width/2, 0, half, width/2, height]
        assert body['face_types']['cylinder'] == 1
    actual = body['bbox']['min'] + body['bbox']['max']
    assert all(abs(a-b) < .001 for a, b in zip(actual, expected, strict=True)), (actual, expected)


def generate(slug):
    build, sizes = FAMILIES[slug]
    folder = ROOT / 'shaft-hardware' / slug
    item = folder / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0], 'variants:']
    for index, values in enumerate(sizes):
        p, key, options, specs, seat = build(*values)
        size = ' x '.join(f'{value:g}' for value in options.values())
        title = f"{slug.replace('-', ' ').capitalize()} {size} mm"
        output = folder / ('model.sc' if index == 0 else f'variants/{key}.sc')
        with tempfile.TemporaryDirectory() as tmp:
            raw, model = Path(tmp) / f'{title}.sc', Path(tmp) / 'compact.sc'
            run(p.steps, '--save', raw)
            compact_model(raw, model)
            deltas = (0, 1, 12 - values[1]) if build is rounded_key else (0, 1)
            for delta in deltas:
                verify(model, build, values, delta)
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(model, output)
        print(f'Checked {slug}/{key}', flush=True)
        rows.append(f'  - id: {key}')
        specs['Material'] = 'Carbon steel'
        for label, fields in [('options', options), ('specs', specs), ('seat', seat)]:
            rows.append(f'    {label}:')
            for field, value in fields.items():
                rows.append(f'      {field}: {value if isinstance(value, str) else f"{value:g} mm"}')
    item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    choices = [*SHAFT_DEFAULTS, *FAMILIES]
    parser.add_argument('--item', choices=choices)
    args = parser.parse_args()
    for slug in [args.item] if args.item else choices:
        if slug in SHAFT_DEFAULTS:
            generate_shafts(slug)
        else:
            generate(slug)

"""Generate editable metric shafts and keys from nominal dimensions."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from motion import CLI, ROOT, Part, compact_model, run


def keyed_shaft(diameter, length, width, depth):
    p = Part(Diameter=diameter, Length=length, KeyWidth=width, KeyDepth=depth,
             EdgeBreak='Diameter / 40')
    p.add('solid.cylinder', name='Shaft stock', body_name='Shaft', axis='X',
          base=[0, 0, 0], diameter='Diameter', height='Length')
    p.add('solid.chamfer', name='Lead-ins', distance='EdgeBreak',
          edges=[[x, 0, -diameter/2] for x in (0, length)])
    p.add('solid.box', name='Full-length keyway', operation='cut', length='Length + 2 mm',
          width='KeyWidth', height='KeyDepth + 1 mm', corner=[-1, '-KeyWidth/2', 'Diameter/2 - KeyDepth'])
    p.finish('Shaft', '#9ca9b6')
    return p, f'd{diameter}-{length}', {'Diameter': diameter, 'Length': length}, {
        'Keyway width': width, 'Keyway depth': depth}, {'Keyway length': length, 'Keyway direction': '+Z'}


def rounded_key(width, length):
    p = Part(Width=width, Length=length, Height='Width', EdgeBreak='Width / 20')
    p.add('sketch.create', name='Parallel key plan', plane='XY')
    p.add('sketch.slot.overall', p0=['-Length/2', 0], p1=['Length/2', 0], width='Width')
    p.add('sketch.solve')
    p.add('sketch.finish')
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
    'keyed-shaft': (keyed_shaft, [
        (22, 200, 6, 3.5), (10, 300, 3, 1.8), (12, 300, 4, 2.5),
        (14, 200, 5, 3), (18, 200, 6, 3.5)]),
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
    if build is keyed_shaft:
        diameter, length, width, depth = values
        length += delta
        radius = diameter / 2
        expected = [0, -radius, -radius, length, radius, math.sqrt(radius**2 - (width/2)**2)]
        # The slot floor spans the stock and its vertical side faces straddle Y=0.
        faces, = run([{'command': 'model.faces', 'params': {'body': 'Shaft'}}], '--in', model, *args)
        planes = [f for f in faces['faces'] if f['surface_type'] == 'plane']
        assert any(abs(f['centroid'][2] - (radius-depth)) < .001 and
                   abs(f['area'] - length*width) < .001 for f in planes)
        for side in (-width/2, width/2):
            assert any(abs(f['centroid'][1] - side) < .001 for f in planes)
    elif build is rounded_key:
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
            for delta in (0, 1):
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
    parser.add_argument('--item', choices=FAMILIES)
    args = parser.parse_args()
    for slug in [args.item] if args.item else FAMILIES:
        generate(slug)

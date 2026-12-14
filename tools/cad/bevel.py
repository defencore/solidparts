"""Generate straight bevel gears and matching 90 degree miter sets."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run

# Outer module, tooth count, face width along the pitch cone, bore.
SIZES = [(2, 20, 8, 10), (2, 24, 9, 12), (1.5, 20, 6, 8), (1.5, 24, 7, 10)]
FAMILIES = {'bevel-gear': 'gears', 'miter-gear-pair': 'gear-drives'}


def blank(p, body):
    # The pitch-cone apex is the origin. The large end faces away from it.
    for key, expr in {
        'Heel': 'Teeth * Module / 2',
        'Toe': 'Heel - FaceWidth * sin(45 deg)',
        'HeelSpan': 'Module * sin(45 deg)',
        'ToeSpan': 'HeelSpan * Toe / Heel',
        'Chamfer': 'Module * 0.15',
        'Back': 'Heel + HeelSpan * 1.50',
        'Front': 'Toe + ToeSpan * 1.50',
    }.items():
        p.add('parameters.add', name=key, expression=expr)
    p.add('sketch.create', name='Turning profile', plane='XZ')
    outline = [
        ('Bore/2 + Chamfer', 'Front'),
        ('Toe - ToeSpan * 1.5', 'Front'),
        ('Toe + ToeSpan', 'Toe - ToeSpan'),
        ('Heel + HeelSpan', 'Heel - HeelSpan'),
        ('Heel - HeelSpan * 1.5', 'Back'),
        ('HubRadius', 'Back'),
        ('HubRadius', 'Back + HubLength - Chamfer'),
        ('HubRadius - Chamfer', 'Back + HubLength'),
        ('Bore/2 + Chamfer', 'Back + HubLength'),
        ('Bore/2', 'Back + HubLength - Chamfer'),
        ('Bore/2', 'Front + Chamfer'),
    ]
    p.add('sketch.line', closed=True, points=[[x, f'-({z})'] for x, z in outline])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name='Turn gear blank', axis='Z', operation='new', body_name=body)


def cut_teeth(p):
    # Virtual pitch and base radii in units of local module. The two profiles
    # use the same angular stations and converge on the actual pitch apex.
    def scalar(key, expr, unit=''):
        p.add('parameters.add', name=key, expression=expr, unit=unit)

    scalar('Pressure', '20 deg', 'deg')
    scalar('Virtual', 'Teeth / sqrt(2)')
    scalar('Base', 'Virtual * cos(Pressure)')
    # Add 0.025 module of clearance on each side of each tooth space.
    scalar('HalfGap', '(pi / 4 + 0.025) / Virtual - tan(Pressure) + Pressure / 1 rad')
    flank = []
    stations = [
        ('Virtual - 1.25', '0 deg'), ('Base', '0 deg'),
        ('(2*Base + Virtual)/3', None), ('(Base + 2*Virtual)/3', None),
        ('Virtual', 'Pressure'), ('Virtual + 0.45', None),
        ('Virtual + 0.88', None), ('Virtual + 1.3', None),
    ]
    for i, (radius, angle) in enumerate(stations):
        scalar(f'R{i}', radius)
        scalar(f'Roll{i}', angle or f'acos(Base/R{i})', 'deg')
        scalar(f'Gap{i}', f'(HalfGap + tan(Roll{i}))*1 rad - Roll{i}', 'deg')
        flank.append((f'R{i} * sin(Gap{i})', f'Virtual - R{i} * cos(Gap{i})'))
    outline = flank + [(f'-{x}', y) for x, y in reversed(flank)]
    # Leave a full module of cutter travel beyond the cone at either end.
    plane = {'x_dir': [0, 1, 0], 'y_dir': [-math.sqrt(.5), 0, math.sqrt(.5)]}
    sections = []
    for name, offset in [('Outer', 'Heel * sqrt(2) + Module'), ('Inner', 'Toe * sqrt(2) - Module')]:
        scale = name + 'Module'
        p.add('parameters.add', name=scale, expression=f'Module * ({offset}) / (Heel * sqrt(2))')
        p.add('sketch.create', name=name, plane=plane, offset=offset)
        p.add('sketch.line', closed=True, points=[[f'{x} * {scale}', f'({y}) * {scale}'] for x, y in outline])
        p.add('sketch.solve')
        p.add('sketch.finish')
        sections.append({'sketch': name})
    p.add('solid.loft', name='Tooth space', operation='cut', sections=sections)
    p.add('solid.pattern.circular', name='Tooth array', features=['Tooth space'], axis='Z', count='Teeth')


def gear(module, teeth, face, bore, pair):
    p = Part(Module=module, FaceWidth=face, Bore=bore, HubRadius='Bore/2 + Module*2', HubLength='Module*2')
    p.add('parameters.add', name='Teeth', expression=str(teeth), unit='', favorite=True)
    body = 'Driver' if pair else 'Bevel gear'
    blank(p, body)
    cut_teeth(p)
    if pair:
        p.add('parameters.add', name='DriveAngle', expression='0 deg', unit='deg', favorite=True)
        p.add('solid.move', name='Driven axis', bodies=[body], copy=True,
              axis=[0, 1, 0], angle='90 deg', body_name='Driven')
        p.add('solid.move', name='Driver phase', bodies=[body], axis=[0, 0, 1], angle='DriveAngle')
        # Allow odd tooth counts too. After the 90 degree copy, the original
        # cutter is at -Z. Turn it to +Z before adding a half-tooth shift.
        p.add('solid.move', name='Mesh phase', bodies=['Driven'], axis=[1, 0, 0],
              angle='180 deg + 180 deg / Teeth - DriveAngle')
        p.finish('Driven', '#8295aa')
    p.finish(body, STEEL)
    return p


def verify(model, sizes, pair, edit=False):
    module, teeth, face, bore = sizes
    args = []
    if edit:
        module, teeth, face, bore = module + .1, teeth + 1, face + .5, bore + 1
        for key, value in [('Module', module), ('Teeth', teeth), ('FaceWidth', face), ('Bore', bore)]:
            args.extend(['--param', f'{key}={value}'])
    report = json.loads(subprocess.check_output([CLI, 'eval', model, *args]))
    assert not any(f['error'] or f['warning'] for f in report['timeline']), report['timeline']
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    axes = {'Driver': 2, 'Driven': 0} if pair else {'Bevel gear': 2}
    assert report['body_count'] == len(axes)
    heel = teeth * module / 2
    toe = heel - face / math.sqrt(2)
    low = toe * (1 - math.sqrt(2)/teeth)
    high = heel + module*(1.5/math.sqrt(2) + 2)
    for b in report['bodies']:
        axis = axes[b['name']]
        assert b['closed'] and b['material'] == 'Steel' and b['volume_mm3'] > 0
        assert b['face_types']['cone'] == teeth + 5  # tips, two ends and three chamfers
        assert abs(b['bbox']['min'][axis] - low) < .001 and abs(b['bbox']['max'][axis] - high) < .001
    checks = [dict(command='model.faces', params={'body': body}) for body in axes]
    if pair:
        for fraction in (0, .125, .25, .375, .5):
            checks.append(dict(command='parameters.change', params={
                'name': 'DriveAngle', 'expression': f'{fraction * 360/teeth} deg'}))
            checks.append(dict(command='inspect.interference'))
    results = run(checks, '--in', model, *args)
    for axis, result in zip(axes.values(), results[:len(axes)], strict=True):
        walls = [f['cylinder'] for f in result['faces'] if 'cylinder' in f]
        assert {round(2*w['radius'], 5) for w in walls} == {bore, round(bore + 4*module, 5)}
        for wall in walls:
            assert abs(wall['axis'][axis]) > .999
            assert all(abs(x) < .001 for i, x in enumerate(wall['origin']) if i != axis)


def generate(slug):
    pair = slug == 'miter-gear-pair'
    folder = ROOT / FAMILIES[slug] / slug
    item = folder / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0], 'variants:']
    for index, sizes in enumerate(SIZES):
        module, teeth, face, bore = sizes
        key = f'm{module:g}-z{teeth}'.replace('.', '-')
        title = f'{"Miter gear pair" if pair else "Straight bevel gear"} M{module:g} Z{teeth}'
        path = folder / ('model.sc' if index == 0 else f'variants/{key}.sc')
        p = gear(*sizes, pair)
        if pair:
            p.add('inspect.interference')
        with tempfile.TemporaryDirectory() as temp:
            raw, model = Path(temp) / f'{title}.sc', Path(temp) / 'compact.sc'
            run(p.steps, '--save', raw)
            compact_model(raw, model)
            verify(model, sizes, pair)
            verify(model, sizes, pair, edit=True)
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(model, path)
        print(f'Checked {slug}/{key}', flush=True)
        rows.extend([f'  - id: {key}', '    options:', f'      Module: {module:g} mm',
                     f'      Teeth: "{teeth}"', '    specs:'])
        if pair:
            rows.extend(['      Ratio: "1:1"', '      Shaft angle: 90°'])
        rows.extend([f'      Pitch diameter: {module * teeth:g} mm',
                     f'      Face width: {face} mm', '      Pitch angle: 45°',
                     '      Pressure angle: 20°', '      Material: Steel', '    seat:',
                     f'      Shaft diameter: {bore} mm', f'      Hub diameter: {bore + module * 4:g} mm',
                     f'      Hub extension: {module * 2:g} mm',
                     f'      Apex to hub end: {module * (teeth/2 + 1.5/math.sqrt(2) + 2):.2f} mm'])
    item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    options = parser.parse_args()
    for family in [options.item] if options.item else FAMILIES:
        generate(family)

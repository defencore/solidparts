"""Generate involute annuli and same-direction gear pairs with linked revolute joints."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from motion import BRONZE, CLI, ROOT, STEEL, Part, compact_model, run

PINION = 20
STUDY = 'One pinion turn'
FOLDERS = {'internal-gear': 'gears', 'internal-gear-pair': 'gear-drives'}
# Module, tooth count, face width, clearance hole
SIZES = [(1, 40, 8, 3.4), (1, 60, 8, 3.4), (2, 40, 14, 6.6), (2, 60, 14, 6.6)]


def axis(occurrence):
    return dict(occurrence=occurrence, point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])


def design(module, teeth, face, hole, pair):
    rim = 6 * module
    od = (teeth + 2.5) * module + 2 * rim
    p = Part(Module=module, FaceWidth=face, Rim=rim, BoltHole=hole,
             BoltCircle=f'{teeth + 2.5:g} * Module + Rim', EdgeBreak=.35 * module)
    # The generated involute is a fixed spline. Uniform scale changes pitch while
    # compensating the sketch blank and extrusion keeps the rim and width independent.
    scale = f'Module / {module} mm'
    depth = f'FaceWidth / ({scale})'
    profile = dict(module=module, pressure_angle=20, face_width=face, flank_points=8, backlash=.025 * module)
    p.add('gear.insert', name='Annulus', teeth=teeth, internal=True, rim_thickness=rim, **profile)
    p.add('component.activate', component='Annulus')
    p.add('sketch.constraint.fix', sketch='Sketch1', fixed=True, entity='c1.center')
    p.add('sketch.dimension', sketch='Sketch1', entities=['c1'], type='diameter',
          value=f'(BoltCircle + Rim) / ({scale})')
    p.add('sketch.constraint.fix', sketch='Sketch2', fixed=True,
          entities=[f'p{i + 1}' for i in range(teeth * 16)])
    p.add('parameters.change', changes={'d1': depth, 'd2': depth})
    p.add('body.rename', body='Body1', name='Ring')
    p.add('solid.scale', name='Ring module', bodies=['Ring'], factor=scale)
    p.chamfer('Rim breaks', [(od, 0), (od, face)])
    p.add('solid.cylinder', name='Flange hole', operation='cut', diameter='BoltHole',
          height='FaceWidth + 2 mm', base=['BoltCircle / 2', 0, -1], targets=['Ring'])
    p.add('solid.pattern.circular', name='Bolt circle', features=['Flange hole'], axis='Z', count=6)
    p.finish('Ring', STEEL)
    p.add('component.activate', component='root')
    if pair:
        p.add('parameters.add', name='Bore', expression=f'{6 * module} mm', favorite=True)
        p.add('gear.insert', name='Driver', teeth=PINION, **profile)
        p.add('component.activate', component='Driver')
        p.add('sketch.constraint.fix', sketch='Sketch3', fixed=True,
              entities=[f'p{i + 1}' for i in range(PINION * 18)])
        p.add('body.rename', body='Body2', name='Pinion')
        p.add('parameters.change', name='d10', expression=depth)
        p.add('solid.scale', name='Pinion module', bodies=['Pinion'], factor=scale)
        p.bore('FaceWidth', targets=['Pinion'])
        p.chamfer('Bore entries', [(6 * module, 0), (6 * module, face)])
        p.finish('Pinion', BRONZE)
        p.add('component.activate', component='root')
        p.add('joint.as_built', type='revolute', a='root', b='Annulus:1', name='Output')
        p.add('joint.create', type='revolute', a=axis('root'), b=axis('Driver:1'), flip=True,
              offset_x=f'{(teeth - PINION) / 2:g} * Module', name='Input')
        p.add('joint.gear', a='Input', b='Output', ra=PINION, rb=teeth, internal=True)
        p.add('motion.study', name=STUDY, steps=72, keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    p.add('inspect.interference')
    return p


def check(path, module, teeth, face, hole, pair, edited):
    rim = bore = 6 * module + edited
    module += .25 * edited
    face += edited
    changes = {'Module': module, 'FaceWidth': face, 'Rim': rim}
    if pair:
        changes['Bore'] = bore
    args = [arg for key, val in changes.items() for arg in ('--param', f'{key}={val:g} mm')] if edited else []
    data = json.loads(subprocess.check_output([CLI, 'eval', path, *args]))
    assert not any(step['error'] or step['warning'] for step in data['timeline'])
    assert all(sketch['dof'] == 0 for sketch in data['sketches'])
    assert len(data['bodies']) == 1 + pair
    for body in data['bodies']:
        assert body['closed'] and body['volume_mm3'] > 0
        assert abs(body['bbox']['max'][2] - face) < .001 and abs(body['bbox']['min'][2]) < .001
    ring = data['bodies'][0]
    bolt_circle = (teeth + 2.5) * module + rim
    assert abs(2 * ring['bbox']['max'][0] - (bolt_circle + rim)) < .001
    assert ring['face_types']['other'] == 2 * teeth
    checks = Part()
    checks.add('inspect.holes')
    checks.add('inspect.interference')
    if pair:
        checks.add('joint.list')
        checks.add('motion.trace', occurrence='Annulus:1', point=[10, 0, 0], study=STUDY, samples=5)
        # Sample the full mesh cycle from tooth to tooth. The other teeth repeat it.
        for step in range(1, 13):
            checks.add('joint.drive', joint='Input', value=step * 360 / (12 * PINION))
            checks.add('inspect.interference')
    result = run(checks.steps, '--in', path, *args)
    holes = result[0]['holes']
    flange = [h for h in holes if h['body'] == 'Ring']
    assert len(flange) == 6
    for h in flange:
        assert h['through'] and abs(h['diameter'] - hole) < .001
        assert abs(2 * math.hypot(*h['center'][:2]) - bolt_circle) < .001
    if pair:
        pinion = data['bodies'][1]
        assert pinion['face_types']['other'] == 2 * PINION
        assert abs(pinion['center_of_mass'][0] - module * (teeth - PINION) / 2) < .001
        shaft, = [h for h in holes if h['body'] == 'Pinion']
        assert shaft['through'] and abs(shaft['diameter'] - bore) < .001
        joints, trace = result[2:4]
        assert not (joints['floating'] or joints['conflicts'] or joints['errors'])
        assert all(drive['moved'] for drive in result[4::2])
        assert len(trace['points']) == 5
        for i, point in enumerate(trace['points']):
            angle = math.pi * i * PINION / (2 * teeth)
            assert math.dist(point, [10 * math.cos(angle), 10 * math.sin(angle), 0]) < .001


def generate(slug):
    pair = slug == 'internal-gear-pair'
    folder = ROOT / FOLDERS[slug] / slug
    item = folder / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for i, (module, teeth, face, hole) in enumerate(SIZES):
        key = f'm{module}-z{teeth}'
        target = folder / ('model.sc' if i == 0 else f'variants/{key}.sc')
        with tempfile.TemporaryDirectory() as tmp:
            model = Path(tmp) / f"{slug.replace('-', ' ').capitalize()} M{module} Z{teeth}.sc"
            compact = Path(tmp) / 'compact.sc'
            run(design(module, teeth, face, hole, pair).steps, '--save', model)
            compact_model(model, compact)
            for edited in (False, True):
                check(compact, module, teeth, face, hole, pair, edited)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(compact, target)
        print(f'Checked {slug}/{key}', flush=True)
        options = {'Module': f'{module} mm', 'Ring teeth' if pair else 'Teeth': teeth}
        specs, seat = {}, {}
        if pair:
            specs.update({'Pinion teeth': PINION, 'Ratio': f'"{teeth // PINION}:1"',
                          'Center distance': f'{module * (teeth - PINION) / 2:g} mm',
                          'Pinion pitch diameter': f'{PINION * module} mm',
                          'Ring pitch diameter': f'{teeth * module} mm', 'Rotation': 'Same direction'})
            seat['Pinion bore'] = f'{6 * module} mm'
        else:
            specs.update({'Pitch diameter': f'{module * teeth} mm', 'Tip diameter': f'{module * (teeth - 2)} mm',
                          'Root diameter': f'{module * (teeth + 2.5):g} mm'})
        specs.update({'Pressure angle': '20°', 'Face width': f'{face} mm',
                      'Outside diameter': f'{module * (teeth + 14.5):g} mm',
                      'Material': 'Steel ring and bronze pinion' if pair else 'Steel'})
        seat.update({'Mounting holes': f'6 × Ø{hole} mm', 'Bolt circle': f'{module * (teeth + 8.5):g} mm'})
        rows.append(f'  - id: {key}')
        for name, values in [('options', options), ('specs', specs), ('seat', seat)]:
            rows.append(f'    {name}:')
            rows.extend(f'      {key}: {value}' for key, value in values.items())
    item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FOLDERS)
    args = parser.parse_args()
    for name in [args.item] if args.item else FOLDERS:
        generate(name)

"""Generate straight racks and linked rack-and-pinion drives in SolidCraft."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import BRONZE, CLI, ROOT, STEEL, Part, compact_model, run, spur_blank


FOLDERS = {
    'gear-rack': ROOT / 'gears/gear-rack',
    'rack-and-pinion': ROOT / 'gear-drives/rack-and-pinion',
}


def pinion(p, module, teeth):
    p.add('parameters.add', name='Bore', expression='5 * Module', favorite=True)
    spur_blank(p, 'Driving gear', 'Pinion', teeth, module, 5*module, backlash=.02*module)
    p.cylinder('Raised hub', 'Bore + 4 * Module', '2 * Module', 'FaceWidth', 'join')
    p.bore('FaceWidth + 2 * Module')
    p.chamfer('Bore and hub lead-ins', [(5*module, 0), (5*module, 7*module), (9*module, 7*module)],
              '0.2 * Module')
    p.add('solid.cylinder', name='Web opening', operation='cut', diameter='2.3 * Module',
          height='FaceWidth + 2 mm', base=['PitchRadius - 3.5 * Module', 0, -1])
    p.add('solid.pattern.circular', name='Six openings', features=['Web opening'], axis='Z', count=6)
    p.finish('Pinion', BRONZE)
    p.add('component.activate', component='root')
    p.add('occurrence.ground', occurrence='Driving gear:1', grounded=False)


def rack(p, module, teeth):
    p.add('solid.box', name='Rack back', body_name='Rack', length='RackLength', width='BackHeight',
          height='FaceWidth', corner=['-RackLength/2', 'RootY - BackHeight', 0])
    p.add('solid.chamfer', name='Back edge breaks', body='Rack', distance='0.25 * Module',
          edges=[[0, -(teeth/2 + 6.25)*module, z] for z in (0, 5*module)])
    p.add('sketch.create', name='Straight flanks', plane='XY')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['FirstX - RootHalf', 'RootY'], ['FirstX - TipHalf', 'TipY'],
        ['FirstX + TipHalf', 'TipY'], ['FirstX + RootHalf', 'RootY']])
    p.add('sketch.finish')
    p.add('solid.extrude', name='Rack tooth', operation='join', distance='FaceWidth')
    p.add('solid.pattern.rectangular', name='Pitch along X', features=['Rack tooth'],
          dir1=[1, 0, 0], count1='ToothPairs * 2', spacing1='Pitch')
    p.add('solid.cylinder', name='Mounting hole', operation='cut', diameter='MountBore',
          height='FaceWidth + 2 mm', base=['-RackLength/2 + 2*Pitch', 'RootY - BackHeight/2', -1])
    p.add('solid.pattern.rectangular', name='Mounting row', features=['Mounting hole'],
          dir1=[1, 0, 0], count1=4, spacing1='(RackLength - 4*Pitch)/3')
    p.finish('Rack', STEEL)


def design(module, count, teeth):
    # Center the gap between the two middle teeth below a pinion tooth at -Y.
    assert count % 2 == 0 and teeth % 4 == 0
    p = Part(Module=module, FaceWidth='5 * Module', BackHeight='5 * Module', MountBore='2.2 * Module')
    p.add('parameters.add', name='ToothPairs', expression=str(count//2), unit='', favorite=True)
    if teeth:
        p.add('parameters.add', name='PitchRadius', expression=f'Module * {teeth//2}')
    for key, expr in dict(
        Pitch=f'{math.pi} * Module', RackLength='2 * ToothPairs * Pitch',
        LineY='-PitchRadius' if teeth else '0 mm', Relief='0.02 * Module',
        RootY='LineY - 1.25 * Module', TipY='LineY + Module',
        RootHalf='Pitch / 4 - Relief / 2 + 1.25 * Module * tan(20 deg)',
        TipHalf='Pitch / 4 - Relief / 2 - Module * tan(20 deg)',
        FirstX='(Pitch - RackLength)/2'
    ).items():
        p.add('parameters.add', name=key, expression=expr)
    if teeth:
        pinion(p, module, teeth)
        p.add('component.create', name='Linear rack', grounded=False)
    rack(p, module, teeth)
    if teeth:
        p.add('component.activate', component='root')
        p.add('joint.as_built', type='revolute', a='root', b='Driving gear:1', name='Rotation')
        p.add('joint.as_built', type='slider', a='root', b='Linear rack:1', name='Translation',
              at=dict(occurrence='Linear rack:1', point=[0, 0, 0], z=[1, 0, 0]))
        p.add('joint.rack_pinion', a='Rotation', b='Translation', radius='PitchRadius')
        p.add('motion.study', name='Rack stroke', steps=72,
              keys=[dict(joint='Rotation', points=[[0, 0], [18, 90], [54, -90], [72, 0]])])
        p.add('inspect.interference')
    return p


def close(a, b):
    assert abs(a - b) < .001, (a, b)


def verify(model, module, count, teeth, edit=False):
    args = []
    if edit:
        module += .25
        count += 2
        args = ['--param', f'Module={module}', '--param', f'ToothPairs={count//2}',
                '--param', f'FaceWidth={5*module+1}']
        if teeth:
            args += ['--param', f'Bore={5*module+.25}']
    width = 5*module + int(edit)
    report = json.loads(subprocess.check_output([CLI, 'eval', model, *args]))
    assert all(not (s['error'] or s['warning']) for s in report['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    bodies = {b['name']: b for b in report['bodies']}
    assert len(bodies) == 1 + bool(teeth)
    assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies.values())

    checks = Part()
    checks.add('model.faces', body='Rack')
    if teeth:
        checks.add('model.faces', body='Pinion')
        checks.add('joint.list')
        angles = [360 / teeth * i / 8 for i in range(9)] + [-90, 90]
        for angle in angles:
            checks.add('joint.drive', joint='Rotation', value=angle)
            checks.add('inspect.interference')
            checks.add('inspect.measure', bodies=['Rack'])
    results = run(checks.steps, '--in', model, *args)

    pitch = math.pi*module
    radius = module*teeth/2
    half = count*pitch/2
    box = bodies['Rack']['bbox']
    target = [-half, -radius-6.25*module, 0, half, -radius+module, width]
    for actual, expected in zip(box['min'] + box['max'], target, strict=True):
        close(actual, expected)
    faces = results[0]['faces']
    planes = [f for f in faces if f['plane_normal']]
    tips = sorted(f['centroid'][0] for f in planes if abs(f['centroid'][1] + radius - module) < .001)
    assert len(tips) == count
    for i, x in enumerate(tips):
        close(x, (i+.5)*pitch-half)
    assert sum(abs(f['plane_normal'][1] - math.sin(math.radians(20))) < 1e-6 for f in planes) == 2*count
    holes = sorted((f['cylinder'] for f in faces if 'cylinder' in f), key=lambda c: c['origin'][0])
    assert len(holes) == 4
    for i, hole in enumerate(holes):
        close(hole['radius'], 1.1*module)
        close(hole['origin'][0], (half-2*pitch)*(2*i/3-1))
        close(hole['origin'][1], -radius - 3.75*module)
    if teeth:
        close(bodies['Pinion']['bbox']['max'][2], width + 2*module)
        assert any(abs(c['radius']*2 - (5*module + .25*edit)) < .001 and
                   math.hypot(*c['origin'][:2]) < .001 for c in
                   (f['cylinder'] for f in results[1]['faces'] if 'cylinder' in f))
        joints = results[2]
        assert not joints['errors'] and not joints['conflicts']
        close(joints['links'][0]['ratio'], math.radians(1)*radius)
        for angle, result in zip(angles, results[5::3], strict=True):
            close(result['bodies'][0]['center_of_mass'][0], math.radians(angle)*radius)


def mm(value):
    return f'{value:.3f}'.rstrip('0').rstrip('.') + ' mm'


def generate(slug):
    folder = FOLDERS[slug]
    item = folder / 'item.yml'
    lines = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    drive = slug == 'rack-and-pinion'
    for module in (2, 1, 1.5):
        for number in ((20, 24) if drive else (28, 40)):
            count, teeth = (28, number) if drive else (number, 0)
            key = f'm{module:g}-z{number}'.replace('.', 'p')
            output = folder / ('model.sc' if len(lines) == 2 else f'variants/{key}.sc')
            with tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp) / f'{slug.replace("-", " ").capitalize()} {key.upper()}.sc'
                model = Path(tmp) / 'compact.sc'
                run(design(module, count, teeth).steps, '--save', raw)
                compact_model(raw, model)
                for edit in (False, True):
                    verify(model, module, count, teeth, edit)
                output.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(model, output)
            print(f'Checked {slug}/{key}', flush=True)
            pitch = math.pi*module
            options = {'Module': mm(module), 'Pinion teeth' if drive else 'Rack teeth': number}
            specs = {'Rack teeth': count, 'Pitch diameter': mm(teeth*module),
                     'Travel per turn': mm(teeth*pitch)} if drive else {}
            specs.update({'Rack length': mm(count*pitch), 'Tooth pitch': mm(pitch),
                          'Pressure angle': '20°', 'Face width': mm(5*module),
                          'Rack height': mm(7.25*module), 'Material': 'Steel and bronze' if drive else 'Steel'})
            seat = {'Shaft diameter': mm(5*module), 'Axis to pitch line': mm(teeth*module/2)} if drive else {}
            seat.update({'Mounting holes': '4 × Ø' + mm(2.2*module),
                         'Hole spacing': mm((count-4)*pitch/3), 'End offset': mm(2*pitch)})
            lines.append(f'  - id: {key}')
            for label, fields in [('options', options), ('specs', specs), ('seat', seat)]:
                lines.append(f'    {label}:')
                for name, value in fields.items():
                    lines.append(f'      {name}: {value}')
    item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FOLDERS)
    args = parser.parse_args()
    for item in [args.item] if args.item else FOLDERS:
        generate(item)

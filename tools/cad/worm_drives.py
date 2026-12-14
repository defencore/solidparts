"""Build editable cylindrical worm drives and check their linked motion."""
from itertools import product
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import CLI, ROOT, BRONZE, STEEL, Part, compact_model, run

FOLDER = ROOT / 'gear-drives/worm-gear-drive'
Q = 10  # Worm pitch diameter in axial modules
WIDTH = 5  # Wheel face width in axial modules
PITCHES = 6  # Flight length in axial pitches
FLANKS = 6


def build(module, teeth, starts, bore):
    beta = math.atan(starts/Q)
    p = Part(Module=module, Journal=5*module, JournalLength=4*module, Bore=bore, HubLength=2*module)
    for name, expr in {
        'WormPitch': 'Module * pi',
        'Lead': f'WormPitch * {starts}',
        'ThreadLength': f'WormPitch * {PITCHES}',
        'BarrelLength': 'ThreadLength + WormPitch',
        'WormRadius': f'Module * {Q/2:g}',
        'RootRadius': 'WormRadius - Module * 1.25',
        'TipRadius': 'WormRadius + Module',
        'PitchHalf': 'Module * (pi/4 - 0.05)',
        'TipHalf': 'PitchHalf - Module * tan(20 deg)',
        'RootHalf': 'PitchHalf + 1.35 * Module * tan(20 deg)',
        'CenterDistance': f'Module * {teeth/2:g} + WormRadius',
        'FaceWidth': f'Module * {WIDTH}',
        'RimBreak': 'Module * 0.15',
    }.items():
        p.add('parameters.add', name=name, expression=expr)

    # The pitch tangent of the wheel helix follows the worm lead at the common point.
    p.add('gear.insert', name='Driven wheel', module=module, teeth=teeth,
          face_width=module*WIDTH, flank_points=FLANKS, pressure_angle=20,
          helix_angle=math.degrees(beta), backlash=module*.05)
    p.add('component.activate', component='Driven wheel')
    p.add('sketch.constraint.fix', sketch='Sketch1', fixed=True,
          entities=[f'p{i+1}' for i in range(2*(FLANKS+1)*teeth)])
    p.add('sketch.constraint.fix', sketch='Sketch2', fixed=True, entities=['l1.end'])
    p.add('browser.visibility', items=['Sketch1', 'Sketch2'], visible=False)
    p.add('body.rename', body='Body1', name='Wheel')
    p.add('solid.scale', name='Scale wheel with axial pitch', bodies=['Wheel'],
          factor=f'Module / {module:g} mm', origin=[0, 0, 0])
    p.cylinder('Wheel hub', 'Bore + 3 * Module', 'HubLength', 'FaceWidth', 'join')
    p.bore('FaceWidth + HubLength')
    top = module * (WIDTH + 2)
    p.chamfer('Bore and hub lead-ins', [(bore, 0), (bore, top), (bore+3*module, top)], 'RimBreak')
    p.finish('Wheel', BRONZE)
    p.add('component.activate', component='root')
    p.add('occurrence.ground', occurrence='Driven wheel:1', grounded=False)

    p.add('component.create', name='Worm shaft', grounded=False)
    p.add('solid.cylinder', name='Worm barrel', axis='X', radius='RootRadius',
          base=['-BarrelLength / 2', 0, 0], height='BarrelLength', body_name='Worm')
    # Extend the trapezoid 0.1 module below the barrel for a proper union.
    p.add('sketch.create', name='Axial tooth section', plane='XY')
    p.add('sketch.line', infer=False, closed=True, points=[
        ['-ThreadLength/2 - RootHalf', 'RootRadius - Module * 0.1'],
        ['-ThreadLength/2 - TipHalf', 'TipRadius'],
        ['-ThreadLength/2 + TipHalf', 'TipRadius'],
        ['-ThreadLength/2 + RootHalf', 'RootRadius - Module * 0.1']])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.coil', name='Worm flight', sketch='Axial tooth section', axis='X',
          revolutions=PITCHES//starts, pitch='Lead', operation='join', clockwise=False)
    if starts > 1:
        p.add('solid.pattern.circular', name='Additional starts', features=['Worm flight'],
              count=starts, axis='X')
    p.add('solid.cylinder', name='Bearing journals', axis='X', diameter='Journal',
          base=['-BarrelLength/2 - JournalLength', 0, 0],
          height='BarrelLength + 2 * JournalLength', operation='join')
    shaft_end = module * (math.pi * (PITCHES+1) / 2 + 4)
    p.add('solid.chamfer', name='Journal lead-ins', distance='RimBreak',
          edges=[[side * shaft_end, 0, -2.5*module] for side in (-1, 1)])
    p.finish('Worm', STEEL)
    p.add('component.activate', component='root')

    # At the midplane a worm crest lies on +Y at X=0. Place a tooth gap on -Y.
    assert teeth % 4 == 0 and PITCHES % starts == 0
    phase = 180 / teeth - math.degrees(WIDTH * math.tan(beta) / teeth)
    shaft = dict(z=[1, 0, 0], x=[0, 1, 0], point=[0, 0, 0])
    wheel = dict(z=[0, 0, 1], x=[1, 0, 0], point=[0, 0, 0])
    p.add('joint.create', type='revolute', a=dict(occurrence='root', **shaft),
          b=dict(occurrence='Worm shaft:1', **shaft), flip=True, offset_x='-CenterDistance', name='Input')
    p.add('joint.create', type='revolute', a=dict(occurrence='root', **wheel),
          b=dict(occurrence='Driven wheel:1', **wheel), flip=True,
          offset='-FaceWidth / 2', angle=phase, name='Output')
    p.add('joint.gear', a='Input', b='Output', ra=starts, rb=teeth)
    p.add('motion.study', name='One worm turn', steps=72,
          keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    p.add('inspect.interference')
    return p


def close(actual, expected):
    assert abs(actual-expected) < .002, (actual, expected)


def check(model, module, teeth, starts, bore, edit=False):
    journal, extension, hub = 5 * module, 4 * module, 2 * module
    args = ['--in', model]
    if edit:
        module, journal, extension = module + .25, journal + 1, extension + 1
        bore, hub = bore + 1, hub + 1
        for key, value in [('Module', module), ('Bore', bore), ('HubLength', hub),
                           ('Journal', journal), ('JournalLength', extension)]:
            args += ['--param', f'{key}={value:g} mm']
    result = json.loads(subprocess.check_output([CLI, 'eval', *args]))
    assert not any(t['error'] or t['warning'] for t in result['timeline'])
    assert all(s['dof'] == 0 for s in result['sketches'])
    bodies = {b['name']: b for b in result['bodies']}
    assert set(bodies) == {'Worm', 'Wheel'}
    assert all(b['closed'] and b['material'] != 'Default' for b in bodies.values())
    shaft = bodies['Worm']['bbox']
    center = module * (Q + teeth)/2
    half = math.pi * (PITCHES + 1) * module / 2 + extension
    tip = (Q + 2) * module / 2
    for key, sign in [('min', -1), ('max', 1)]:
        close(shaft[key][0], sign * half)
        close(shaft[key][1], -center + sign * tip)
        close(shaft[key][2], sign * tip)
    wheel = bodies['Wheel']['bbox']
    close(wheel['min'][2], -WIDTH * module / 2)
    close(wheel['max'][2], WIDTH * module / 2 + hub)

    checks = Part()
    checks.add('model.faces', body='Wheel')
    checks.add('model.faces', body='Worm')
    checks.add('joint.list')
    for angle in range(0, 361, 30):
        checks.add('joint.drive', joint='Input', value=angle)
        checks.add('inspect.interference')
    faces, shaft_faces, joints = run(checks.steps, *args)[:3]
    close(joints['links'][0]['ratio'], -starts/teeth)
    bore_cylinder, = (f['cylinder'] for f in faces['faces'] if 'cylinder' in f
                      and abs(f['cylinder']['radius'] - bore/2) < .001)
    close(abs(bore_cylinder['axis'][2]), 1)
    close(math.hypot(*bore_cylinder['origin'][:2]), 0)
    seats = [f['cylinder'] for f in shaft_faces['faces'] if 'cylinder' in f
             and abs(f['cylinder']['radius'] - journal/2) < .001]
    assert len(seats) == 2
    for seat in seats:
        close(abs(seat['axis'][0]), 1)
        close(seat['origin'][1], -center)
        close(seat['origin'][2], 0)


def mm(value):
    return f'{value:g} mm'


def configurations():
    sizes = product((10, 8), (2, 1.5), (20, 32), (1, 2))
    for i, (bore, module, teeth, starts) in enumerate(sizes):
        code = f'm{module:g}-z{teeth}-s{starts}-d{bore}'.replace('.', 'p')
        target = FOLDER / ('model.sc' if i == 0 else f'variants/{code}.sc')
        yield target, code, module, teeth, starts, bore


def write_catalog(configs):
    item = FOLDER / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for target, code, module, teeth, starts, bore in configs:
        assert target.exists()
        ratio = teeth // starts
        options = {'Module': mm(module), 'Ratio': f'"{ratio}:1"', 'Wheel bore': mm(bore)}
        specs = {'Worm starts': starts, 'Wheel teeth': teeth,
                 'Center distance': mm((teeth+Q)*module/2),
                 'Worm pitch diameter': mm(Q*module),
                 'Wheel pitch diameter': mm(teeth*module),
                 'Face width': mm(WIDTH*module),
                 'Worm lead': mm(round(math.pi*module*starts, 3)),
                 'Lead angle': f'{math.degrees(math.atan(starts/Q)):.3f}°',
                 'Hand': 'Right', 'Shaft angle': '90°',
                 'Material': 'Steel and bearing bronze'}
        seat = {'Hub extension': mm(2*module),
                'Worm journal': mm(5*module), 'Journal length': mm(4*module),
                'Overall shaft length': mm(round(((PITCHES+1)*math.pi + 8)*module, 3))}
        rows.append(f'  - id: {code}')
        for label, fields in [('options', options), ('specs', specs), ('seat', seat)]:
            rows.append(f'    {label}:')
            rows.extend(f'      {key}: {value}' for key, value in fields.items())
    item.write_text('\n'.join(rows)+'\n')


def generate():
    configs = list(configurations())
    for target, code, module, teeth, starts, bore in configs:
        ratio = teeth // starts
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / f'Worm drive {ratio} to 1 m{module:g} d{bore}.sc'
            model = Path(tmp) / 'compact.sc'
            run(build(module, teeth, starts, bore).steps, '--save', raw)
            compact_model(raw, model)
            for edit in [False, True]:
                check(model, module, teeth, starts, bore, edit)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(model, target)
        print('Checked', code, flush=True)
    write_catalog(configs)


if __name__ == '__main__':
    generate()

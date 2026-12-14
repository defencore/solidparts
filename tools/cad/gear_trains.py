"""Generate one- and two-stage external spur drives with linked revolute joints."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from motion import CLI, ROOT, STEEL, Part, compact_model, run


PAIR = 'spur-gear-pair'
COMPOUND = 'compound-gear-train'
INPUT, OUTPUT = 'Input pinion', 'Output wheel'
WHEEL, PINION = 'Intermediate wheel', 'Intermediate pinion'
BORES = {INPUT: 'InputBore', OUTPUT: 'OutputBore', WHEEL: 'MiddleBore', PINION: 'MiddleBore'}
COLORS = {INPUT: '#c89b60', WHEEL: '#8195ac', PINION: '#c89b60', OUTPUT: STEEL}
FLANK_POINTS = 10


def mm(value):
    return f'{value:.12g} mm'


def spur_drive(module, output_teeth, compound):
    # The second pinion turns with the first driven wheel on their common shaft.
    gears = {INPUT: 20}
    if compound:
        gears.update({WHEEL: 40, PINION: 20})
    gears[OUTPUT] = output_teeth
    width, small, middle, large = {1.5: (8, 8, 10, 12), 2: (10, 10, 12, 15)}[module]
    last_distance = module * (20 + output_teeth) / 2
    params = dict(FaceWidth=width, InputBore=small, OutputBore=large)
    seat = {'Input bore': small, 'Output bore': large}
    reduction = output_teeth / 20
    specs = {'Input teeth': '20', 'Output teeth': str(output_teeth)}
    if compound:
        reduction *= 2
        params.update(MiddleBore=middle, FirstCenter=30 * module, SecondCenter=last_distance, StageGap=2)
        seat.update({'Intermediate bore': middle, 'First center distance': params['FirstCenter'],
                     'Second center distance': last_distance, 'Axial gap': params['StageGap']})
        specs.update({'Intermediate wheel teeth': '40', 'Intermediate pinion teeth': '20',
                      'First stage': '2:1', 'Second stage': f'{output_teeth/20:g}:1'})
    else:
        params.update(CenterDistance=last_distance)
        seat['Center distance'] = last_distance
    specs.update({'Face width': mm(width), 'Pressure angle': '20°',
                  'Output rotation': 'Same as input' if compound else 'Opposite input',
                  'Material': 'Steel'})
    options = {'Module': mm(module), 'Ratio': f'{reduction:g}:1'}
    key = f'm{module:g}'.replace('.', '-') + ''.join(f'-z{z}' for z in gears.values())
    record = {'options': options, 'specs': specs, 'seat': {k: mm(v) for k, v in seat.items()}}
    return key, record, gears, params


def build(module, gears, params):
    part = Part(**{k: mm(v) for k, v in params.items()})
    # Insert all gears first. Each contributes a tooth extrusion and a bore cut.
    for name, teeth in gears.items():
        part.add('gear.insert', name=name, module=module, teeth=teeth, pressure_angle=20,
                 backlash=module * .03, face_width=params['FaceWidth'], flank_points=FLANK_POINTS,
                 bore_diameter=params[BORES[name]])
    for i, (name, teeth) in enumerate(gears.items()):
        part.add('component.activate', component=name)
        outline, bore = i*2 + 1, i*2 + 2
        # A root inside the base circle adds a straight extension to each flank.
        extension = 1 - 2.5 / teeth < math.cos(math.radians(20))
        points = 2 * (FLANK_POINTS + extension) * teeth
        part.add('sketch.constraint.fix', sketch=f'Sketch{outline}', fixed=True,
                 entities=[f'p{k+1}' for k in range(points)])
        part.add('parameters.change', name=f'd{outline}', expression='FaceWidth')
        part.add('parameters.change', name=f'd{bore}', expression='FaceWidth')
        part.add('sketch.edit', sketch=f'Sketch{bore}')
        part.add('sketch.constraint.fix', entity='c1.center', fixed=True)
        part.add('sketch.dimension', entities=['c1'], type='diameter', value=BORES[name])
        # A wide bore may consume the annulus used for web openings.
        if name in (WHEEL, OUTPUT) and params[BORES[name]] <= (.43 * teeth - 2) * module:
            # A six-hole web, with the window diameter controlled separately per wheel.
            pitch = module * teeth
            window = 'MiddleWindow' if name == WHEEL else 'OutputWindow'
            part.add('parameters.add', name=window, expression=mm(.17 * pitch), favorite=True)
            for j in range(6):
                angle = j * math.pi / 3
                x, y = [round(.3 * pitch * f(angle), 8) for f in (math.cos, math.sin)]
                part.add('sketch.circle.center', center=[x, y], diameter=window)
                part.add('sketch.constraint.fix', entity=f'c{j+2}.center', fixed=True)
        part.add('sketch.solve')
        part.add('sketch.finish')
        part.add('body.rename', body=f'Body{i+1}', name=name)
        part.finish(name, COLORS[name])
        part.add('component.activate', component='root')

    part.add('occurrence.ground', occurrence=INPUT + ':1', grounded=False)
    # Only even tooth counts need a half-pitch turn to put a space on -X.
    frame = dict(point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])
    positions = {INPUT: (0, 0), OUTPUT: ('CenterDistance', 0)}
    if WHEEL in gears:
        positions.update({WHEEL: ('FirstCenter', 0), PINION: ('FirstCenter', 'FaceWidth + StageGap'),
                          OUTPUT: ('FirstCenter + SecondCenter', 'FaceWidth + StageGap')})
    for i, (name, teeth) in enumerate(gears.items()):
        distance, level = positions[name]
        part.add('joint.create', name=name, type='revolute', a=dict(occurrence=0, **frame),
                 b=dict(occurrence=name + ':1', **frame), flip=True, offset_x=distance, offset=level,
                 angle=180/teeth if i % 2 and teeth % 2 == 0 else 0)
    for a, b in zip(gears, list(gears)[1:]):
        if a == WHEEL:
            part.add('joint.motion_link', a=a, b=b, ratio=1)
        else:
            part.add('joint.gear', a=a, b=b, ra=gears[a], rb=gears[b])
    part.add('inspect.interference')
    return part


def verify(path, module, gears, params, edited):
    compound = WHEEL in gears
    # Widen every gear and change all shaft fits in a single recompute.
    changes = {k: v+1 for k, v in params.items() if edited and
               (k.endswith('Bore') or k in ('FaceWidth', 'StageGap'))}
    args = [a for k, v in changes.items() for a in ('--param', f'{k}={mm(v)}')]
    values = params | changes
    width = values['FaceWidth']
    report = json.loads(subprocess.check_output([CLI, 'eval', path, *args]))
    assert not any(s['error'] or s['warning'] for s in report['timeline']), report['timeline']
    assert all(s['dof'] == 0 for s in report['sketches']), report['sketches']
    bodies = {b['name']: b for b in report['bodies']}
    assert bodies.keys() == gears.keys()
    checks = Part()
    for name in gears:
        checks.add('model.faces', body=name)
    # Rotate far enough to sample one full tooth period at the slowest pinion.
    angle = 36 if compound else 18
    checks.add('joint.sweep', joint=INPUT, **{'from': 0, 'to': angle, 'step': 1})
    checks.add('joint.drive', joint=INPUT, value=angle)
    checks.add('joint.list')
    checks.add('inspect.interference')
    *faces, sweep, drive, joints, _ = run(checks.steps, '--in', path, *args)
    assert sweep['stopped_at'] is None and not sweep['touching_at_start'] and not sweep['budget_exceeded'], sweep
    assert drive['moved'] and not drive.get('held'), drive
    assert not any(joints[k] for k in ('conflicts', 'errors', 'floating')), joints
    turns = {j['name']: j['values'][0]['value'] for j in joints['joints']}
    expected = {INPUT: angle, OUTPUT: angle * (10 if compound else -20) / gears[OUTPUT]}
    if compound:
        expected.update({WHEEL: -angle/2, PINION: -angle/2})
    x = 0
    for i, ((name, teeth), topology) in enumerate(zip(gears.items(), faces, strict=True)):
        assert abs(turns[name] - expected[name]) < .0001, turns
        body = bodies[name]
        assert body['closed'] and body['material'] == 'Steel' and body['volume_mm3'] > 0
        if i % 2:
            x += module * (20 + teeth) / 2
        z = width + values['StageGap'] if i >= 2 else 0
        center = [x, 0, z + width/2]
        assert math.dist(body['center_of_mass'], center) < .001, body
        assert abs(body['bbox']['max'][2] - z - width) < .001
        assert abs(body['bbox']['min'][2] - z) < .001
        assert abs(body['bbox']['max'][0] - x - module*(teeth+2)/2) < .15, body
        cylinders = [f['cylinder'] for f in topology['faces'] if 'cylinder' in f]
        assert len(cylinders) == (7 if i % 2 else 1)
        bore = values[BORES[name]]
        assert any(abs(2*c['radius'] - bore) < .001 and abs(c['axis'][2]) > .999
                   and math.dist(c['origin'][:2], [x, 0]) < .001 for c in cylinders), cylinders


def generate(slug):
    folder = ROOT / 'gear-drives' / slug
    source = folder / 'item.yml'
    rows = [source.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module in (1.5, 2):
        for teeth in (40, 30, 50):
            key, record, gears, params = spur_drive(module, teeth, slug == COMPOUND)
            target = folder / ('model.sc' if len(rows) == 2 else f'variants/{key}.sc')
            with tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp) / f'{slug.replace("-", " ").capitalize()} {key}.sc'
                path = Path(tmp) / 'compact.sc'
                run(build(module, gears, params).steps, '--save', raw)
                compact_model(raw, path)
                for edited in (False, True):
                    verify(path, module, gears, params, edited)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
            print(f'Checked {slug}/{key}', flush=True)
            rows.append(f'  - id: {key}')
            for section, fields in record.items():
                rows.append(f'    {section}:')
                rows += [f'      {k}: "{v}"' for k, v in fields.items()]
    source.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=[PAIR, COMPOUND])
    args = parser.parse_args()
    for item in [args.item] if args.item else [PAIR, COMPOUND]:
        generate(item)

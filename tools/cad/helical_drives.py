"""Build and check matched involute helical pairs on parallel shafts."""
import argparse
import math
from pathlib import Path
import shutil
import tempfile

from motion import ROOT, STEEL, Part, compact_model, run

FAMILIES = {'helical-gear-pair': 25, 'herringbone-gear-pair': 30}
INPUT, OUTPUT = 'Input pinion', 'Output wheel'
SHAFTS = (INPUT, OUTPUT)
BORES = ('InputBore', 'OutputBore')
PINION = 20
FLANK_POINTS = 7


def mm(value):
    return f'{value:.12g} mm'


def build(module, wheel, width, bores, helix, rows, pinion=PINION):
    """Pitch diameters use transverse module and pressure angle."""
    p = Part(Module=mm(module), FaceWidth=mm(width), InputBore=mm(bores[0]), OutputBore=mm(bores[1]))
    p.add('parameters.add', name='HelixAngle', expression=f'{helix} deg', favorite=True, unit='deg')
    p.add('parameters.add', name='CenterDistance', expression=f'Module * {(pinion+wheel)/2:g}')
    gears = dict(zip(SHAFTS, (pinion, wheel), strict=True))
    for i, (name, z) in enumerate(gears.items()):
        p.add('gear.insert', name=name, module=module, teeth=z, flank_points=FLANK_POINTS,
              pressure_angle=20, face_width=width/rows, helix_angle=helix if not i else -helix,
              backlash=module * .03)
    for i, (name, z) in enumerate(gears.items()):
        p.add('component.activate', component=name)
        outline, path = f'Sketch{i*2+1}', f'Sketch{i*2+2}'
        extension = 1 - 2.5 / z < math.cos(math.radians(20))
        count = z * 2 * (FLANK_POINTS + extension)
        p.add('sketch.constraint.fix', sketch=outline, fixed=True,
              entities=[f'p{j+1}' for j in range(count)])
        p.add('sketch.constraint.fix', sketch=path, fixed=True, entities=['l1.end'])
        p.add('browser.visibility', items=[outline, path], visible=False)
        # The twist per row equals its width times tan(beta) divided by pitch radius.
        # Scale the fixed sweep in XY and Z independently to retain the requested beta.
        sign = '-' if i else ''
        p.add('parameters.change', name=f'd{i+1}',
              expression=f'{sign}FaceWidth / (Module * {z*rows/2:g}) * tan(HelixAngle) * 1 rad')
        p.add('body.rename', body=f'Body{i+1}', name=name)
        scale = f'Module / {mm(module)}'
        p.add('solid.scale', name=f'Pitch and width {i+1}', bodies=[name],
              factors=[scale, scale, f'FaceWidth / {mm(width)}'])
        if rows == 2:
            p.add('solid.mirror', name=f'Opposite row {i+1}', bodies=[name], combine=True,
                  plane=dict(origin=[0, 0, 'FaceWidth / 2'], normal=[0, 0, 1]))
        p.bore('FaceWidth', diameter=BORES[i], targets=[name])
        p.finish(name, STEEL if i else '#c89b60')
        p.add('component.activate', component='root')

    p.add('occurrence.ground', occurrence=INPUT + ':1', grounded=False)
    frame = dict(point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])
    # On an even-tooth output, half a pitch puts the first space opposite the pinion.
    for i, (name, z) in enumerate(gears.items()):
        p.add('joint.create', name=name, type='revolute', a=dict(occurrence=0, **frame),
              b=dict(occurrence=name + ':1', **frame), flip=True, offset_x='CenterDistance' if i else 0,
              angle=180/z if i and z % 2 == 0 else 0)
    p.add('joint.gear', a=INPUT, b=OUTPUT, ra=pinion, rb=wheel)
    p.add('motion.study', name='One pinion turn', steps=72,
          keys=[dict(joint=INPUT, points=[[0, 0], [72, 360]])])
    return p


def verify(model, module, wheel, width, bores, rows, helix, edit):
    p = Part()
    p.add('inspect.measure')
    for name in SHAFTS:
        p.add('model.faces', body=name)
    p.add('inspect.interference')
    arc = 360 / PINION
    p.add('joint.sweep', joint=INPUT, **{'from': 0, 'to': arc, 'step': arc/8})
    p.add('joint.drive', joint=INPUT, value=arc)
    p.add('joint.list')
    p.add('inspect.interference')
    args = []
    if edit:
        module += .1
        width += 1
        bores = tuple(d + 1 for d in bores)
        for key, value in [('Module', module), ('FaceWidth', width), *zip(BORES, bores, strict=True)]:
            args.extend(['--param', f'{key}={mm(value)}'])
        args.extend(['--param', f'HelixAngle={helix+2} deg'])
    report, *faces, _, sweep, drive, joints, _ = run(p.steps, '--in', model, *args)
    assert not sweep['touching_at_start'] and not sweep['budget_exceeded'] and sweep['stopped_at'] is None
    assert len(sweep['samples']) == 9 and drive['moved'] and not drive.get('held')
    assert not any(joints[k] for k in ('conflicts', 'errors', 'floating'))
    turns = {j['name']: j['values'][0]['value'] for j in joints['joints']}
    assert math.isclose(turns[INPUT], arc) and math.isclose(turns[OUTPUT], -360/wheel)
    bodies = {b['name']: b for b in report['bodies']}
    assert set(bodies) == set(SHAFTS)
    for i, (name, z) in enumerate(zip(SHAFTS, (PINION, wheel), strict=True)):
        b = bodies[name]
        assert b['closed'] and b['material'] == 'Steel' and b['volume_mm3'] > 0
        assert b['face_types']['other'] == 4 * z * rows
        x = (PINION + wheel) * module/2 if i else 0
        assert math.dist(b['center_of_mass'], [x, 0, width/2]) < .001
        r = (z+2)*module/2
        actual = b['bbox']['min'] + b['bbox']['max']
        target = [x-r, -r, 0, x+r, r, width]
        # A short sweep can stop short of a cardinal point on the tip circle.
        assert all(abs(a-t) < (.001 if j in (2, 5) else .15)
                   for j, (a, t) in enumerate(zip(actual, target, strict=True))), (actual, target)
        bore, = (f['cylinder'] for f in faces[i]['faces'] if 'cylinder' in f)
        assert abs(2 * bore['radius'] - bores[i]) < .001
        assert abs(bore['axis'][2]) > .999 and math.dist(bore['origin'][:2], [x, 0]) < .001


def generate(slug, resume=False):
    folder = ROOT / 'gear-drives' / slug
    item = folder / 'item.yml'
    rows = 2 if slug == 'herringbone-gear-pair' else 1
    helix = FAMILIES[slug]
    records = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module in (2, 1.5):
        for wheel in (30, 20):
            bores = (10, 12) if module == 2 else (8, 10)
            for width in (16, 12):
                code = f'm{module:g}-z{PINION}-z{wheel}-w{width}'.replace('.', 'p')
                target = folder/('model.sc' if len(records) == 2 else f'variants/{code}.sc')
                if not (resume and target.exists()):
                    p = build(module, wheel, width, bores, helix, rows)
                    p.add('inspect.interference')
                    with tempfile.TemporaryDirectory() as tmp:
                        raw = Path(tmp)/f'{slug.replace("-", " ").capitalize()} {code}.sc'
                        model = Path(tmp)/'compact.sc'
                        run(p.steps, '--save', raw)
                        compact_model(raw, model)
                        for edit in (False, True):
                            verify(model, module, wheel, width, bores, rows, helix, edit)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(model, target)
                    print(f'Checked {slug}/{code}', flush=True)
                options = {'Module': mm(module), 'Ratio': f'{wheel/PINION:g}:1', 'Face width': mm(width)}
                specs = {'Input teeth': PINION, 'Output teeth': wheel,
                         'Input pitch diameter': mm(PINION*module), 'Output pitch diameter': mm(wheel*module),
                         'Helix angle': f'{helix}°', 'Pressure angle': '20°',
                         'Output rotation': 'Opposite input', 'Material': 'Steel'}
                if rows == 2:
                    specs['Width per row'] = mm(width / 2)
                seat = {'Input bore': mm(bores[0]), 'Output bore': mm(bores[1]),
                        'Center distance': mm((PINION+wheel)*module/2)}
                records.append(f'  - id: {code}')
                for section, fields in [('options', options), ('specs', specs), ('seat', seat)]:
                    records.append(f'    {section}:')
                    records.extend(f'      {k}: "{v}"' for k, v in fields.items())
                item.write_text('\n'.join(records)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    parser.add_argument('--resume', action='store_true', help='Reuse already checked files after an interruption.')
    args = parser.parse_args()
    for family in [args.item] if args.item else FAMILIES:
        generate(family, args.resume)

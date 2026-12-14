"""Build matched straight and spiral bevel reductions with a common pitch apex."""
import argparse
import json
import subprocess
import math
from pathlib import Path
import shutil
import tempfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run

FAMILIES = {'bevel-gear-pair': 0, 'spiral-bevel-gear-pair': 25}
# Outer transverse module, input and output teeth, face width along the cone.
SIZES = [(m, 16, wheel, m * scale) for scale in (4, 3.5) for m in (2, 1.5) for wheel in (24, 32)]


def blank(p, name, angle):
    """Turn a tapered rim about Z. Input and output use complementary pitch angles."""
    sin, cos = math.sin(angle), math.cos(angle)
    bore = name + 'Bore'
    heel = name + 'Heel'
    toe = name + 'Toe'
    front = name + 'Front'
    back = name + 'Back'
    hub = name + 'Hub'
    for key, expr in {
        heel: f'ConeDistance * {sin}',
        toe: f'(ConeDistance - FaceWidth) * {sin}',
        front: f'(ConeDistance * {cos} + Module * {1.5*sin}) * ToeFactor',
        back: f'ConeDistance * {cos} + Module * {1.5*sin}',
        hub: f'{bore} / 2 + Module * 1.6',
    }.items():
        p.add('parameters.add', name=key, expression=expr)
    p.add('sketch.create', name=name+' profile', plane='XZ')
    profile = [
        (f'{bore}/2 + Chamfer', front),
        (f'{toe} - ToeModule * {1.5*cos}', front),
        (f'{toe} + ToeModule * {cos}', f'(ConeDistance * {cos} - Module * {sin}) * ToeFactor'),
        (f'{heel} + Module * {cos}', f'ConeDistance * {cos} - Module * {sin}'),
        (f'{heel} - Module * {1.5*cos}', back),
        (hub, back),
        (hub, f'{back} + HubLength - Chamfer'),
        (f'{hub} - Chamfer', f'{back} + HubLength'),
        (f'{bore}/2 + Chamfer', f'{back} + HubLength'),
        (f'{bore}/2', f'{back} + HubLength - Chamfer'),
        (f'{bore}/2', f'{front} + Chamfer'),
    ]
    p.add('sketch.line', closed=True, points=[[x, f'-({z})'] for x, z in profile])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name=name+' blank', axis='Z', operation='new', body_name=name)


def gap(teeth, angle, spiral):
    """Back-cone involute tooth space in units of local module."""
    pitch = teeth/(2*math.cos(angle))
    pressure = math.radians(20)
    base = pitch * math.cos(pressure)
    root = pitch - 1.25
    start = max(root, base)
    half = (math.pi/4 + (.07 if spiral else .04))/pitch - math.tan(pressure) + pressure
    radii = [root] if root < base else []
    radii += [start, (start + pitch)/2, pitch, pitch+.5, pitch+.9, pitch+1.35]
    flank = []
    for r in radii:
        phi = math.acos(min(1, base/r))
        a = half + math.tan(phi) - phi
        flank.append((r*math.sin(a), pitch - r*math.cos(a)))
    return flank + [(-x,y) for x,y in reversed(flank)]


def cut(p, name, teeth, angle, spiral, reference, width_ratio):
    """Turn a tooth space along the pitch cone, then index it around its axis."""
    sections = []
    outline = gap(teeth, angle, spiral)
    count = 4 if spiral else 2
    for j in range(count):
        fraction = j / (count - 1)
        # Extend the loft past both the toe and the heel. Spiral section planes
        # rotate by the integral of tan(beta)/r, with opposite hands for the mate.
        angle_step = math.tan(math.radians(spiral)) / math.sin(angle)
        roll = math.log((reference + 1 - fraction*(width_ratio+2))/reference) * angle_step
        ca, sa = math.cos(roll), math.sin(roll)
        plane = dict(x_dir=[-sa, ca, 0], y_dir=[
            -math.cos(angle)*ca, -math.cos(angle)*sa, math.sin(angle)])
        offset = f'ConeDistance + Module - {fraction} * (FaceWidth + 2 * Module)'
        key = f'{name}Station{j}'
        p.add('parameters.add', name=key, expression=f'Module * ({offset}) / ConeDistance')
        p.add('sketch.create', name=key+' profile', plane=plane, offset=offset)
        p.add('sketch.line', closed=True, points=[[f'{x} * {key}', f'{y} * {key}'] for x, y in outline])
        p.add('sketch.solve')
        p.add('sketch.finish')
        sections.append({'sketch': key+' profile'})
    gap_name = name+' tooth space'
    p.add('solid.loft', name=gap_name, operation='cut', targets=[name], sections=sections)
    p.add('solid.pattern.circular', name=name+' tooth array', features=[gap_name], axis='Z', count=teeth)


def build(module, pinion, wheel, width, spiral):
    length = math.hypot(pinion, wheel)/2
    p = Part(Module=module, FaceWidth=width, DriverBore=4*module, DrivenBore=6*module,
             HubLength='Module * 2', ConeDistance=f'Module * {length}', Chamfer='Module * 0.15',
             ToeFactor='(ConeDistance - FaceWidth) / ConeDistance', ToeModule='Module * ToeFactor')
    p.add('parameters.add', name='DriveAngle', unit='deg', expression='0 deg', favorite=True)
    for name, teeth, mate, hand in [('Driver', pinion, wheel, spiral), ('Driven', wheel, pinion, -spiral)]:
        angle = math.atan(teeth / mate)
        blank(p, name, angle)
        cut(p, name, teeth, angle, hand, length, width/module)
    p.add('solid.move', name='Driven axis', bodies=['Driven'], axis=[0, 1, 0], angle='90 deg')
    p.add('solid.move', name='Driver phase', bodies=['Driver'], axis=[0, 0, 1], angle='DriveAngle')
    p.add('solid.move', name='Mesh phase', bodies=['Driven'], axis=[1, 0, 0],
          angle=f'180 deg + 180 deg / {wheel} - DriveAngle * {pinion} / {wheel}')
    p.finish('Driver', '#ca995a')
    p.finish('Driven', STEEL)
    return p


def check_steps(p, pinion):
    p.add('inspect.measure')
    p.add('model.faces', body='Driver')
    p.add('model.faces', body='Driven')
    for i in range(8):
        if i:
            p.add('parameters.change', name='DriveAngle', expression=f'{360 / pinion * i / 8} deg')
        p.add('inspect.interference')
    p.add('parameters.change', name='DriveAngle', expression='0 deg')


def verify(results, module, pinion, wheel, width, db, wb):
    # The first three checks are shape measurements. run() rejects interference,
    # incomplete pair checks and any warning in a solid creation command.
    report, driver, driven = results[:3]
    bodies = {b['name']: b for b in report['bodies']}
    assert set(bodies) == {'Driver', 'Driven'}
    length = module * math.hypot(pinion, wheel)/2
    for name, axis, teeth, other, bore, faces in (
        ('Driver', 2, pinion, wheel, db, driver), ('Driven', 0, wheel, pinion, wb, driven)):
        body = bodies[name]
        assert body['closed'] and body['material'] == 'Steel'
        assert body['face_types']['cone'] == teeth + 5
        angle = math.atan(teeth / other)
        low = (length - width) * (math.cos(angle) - module / length * math.sin(angle))
        high = other * module/2 + module * (1.5 * math.sin(angle) + 2)
        assert abs(body['bbox']['min'][axis] - low) < .001, (body['name'], body['bbox'], low)
        assert abs(body['bbox']['max'][axis] - high) < .001
        walls = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        assert {round(2*w['radius'], 5) for w in walls} == {bore, round(bore + 3.2*module, 5)}
        for wall in walls:
            assert abs(wall['axis'][axis]) > .999
            assert all(abs(x) < .001 for i, x in enumerate(wall['origin']) if i != axis)


def generate(slug):
    spiral = FAMILIES[slug]
    folder = ROOT / 'gear-drives' / slug
    item = folder / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for index, (module, pinion, wheel, width) in enumerate(SIZES):
        key = f'm{module:g}-z{pinion}-z{wheel}-w{width:g}'.replace('.', '-')
        title = f'{"Spiral" if spiral else "Straight"} bevel pair M{module:g} Z{pinion} Z{wheel} W{width:g}'
        path = folder / ('model.sc' if index == 0 else f'variants/{key}.sc')
        pair = build(module, pinion, wheel, width, spiral)
        checks = Part()
        check_steps(checks, pinion)
        with tempfile.TemporaryDirectory() as tmp:
            raw, model = Path(tmp)/f'{title}.sc', Path(tmp)/'compact.sc'
            results = run(pair.steps + checks.steps, '--save', raw)
            verify(results[len(pair.steps):], module, pinion, wheel, width, module*4, module*6)
            compact_model(raw, model)
            report = json.loads(subprocess.check_output([CLI, 'eval', model]))
            assert not any(f['error'] or f['warning'] for f in report['timeline'])
            assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
            args = ['--in', model]
            changed = (module+.1, width+.5, module*4+1, module*6+1)
            for k, v in zip(('Module','FaceWidth','DriverBore','DrivenBore'), changed, strict=True):
                args.extend(['--param', f'{k}={v:g} mm'])
            verify(run(checks.steps, *args), changed[0], pinion, wheel, *changed[1:])
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(model, path)
        print('Checked', slug, key, flush=True)
        angle = math.degrees(math.atan(pinion / wheel))
        rows.extend([
            f'  - id: {key}',
            '    options:',
            f'      Module: {module:g} mm',
            f'      Ratio: "{wheel / pinion:g}:1"',
            f'      Face width: {width:g} mm',
            '    specs:',
            f'      Input teeth: "{pinion}"',
            f'      Output teeth: "{wheel}"',
            f'      Input pitch diameter: {pinion * module:g} mm',
            f'      Output pitch diameter: {wheel * module:g} mm',
            f'      Input pitch angle: {angle:.2f}°',
            f'      Output pitch angle: {90-angle:.2f}°',
            '      Shaft angle: 90°',
            '      Pressure angle: 20°',
            f'      Spiral angle: {spiral}°',
            '      Material: Steel',
            '    seat:',
            f'      Input bore: {module * 4:g} mm',
            f'      Output bore: {module * 6:g} mm',
            f'      Hub extension: {module * 2:g} mm',
            f'      Outer cone distance: {module * math.hypot(pinion,wheel) / 2:.2f} mm',
        ])
        item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    options = parser.parse_args()
    for family in [options.item] if options.item else FAMILIES:
        generate(family)

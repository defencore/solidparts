"""Generate editable offset-axis hypoid layouts with matched spiral directions."""
import json
import math
import subprocess
from pathlib import Path
import shutil
import tempfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run

FOLDER = ROOT / 'gear-drives' / 'hypoid-gear-pair'
DRIVER = 16


def design(wheel):
    """Tangent pitch cones in normal modules at the middle of the face."""
    q = wheel / DRIVER
    # Oversize the pinion relative to the equivalent straight bevel pinion.
    pinion = DRIVER * 1.14 / 2
    driven = wheel / 2
    a = math.asin(-.12)
    cone1 = math.atan(pinion / driven)
    b = math.atan(-math.sin(a) / math.tan(cone1))
    cone2 = math.asin(math.cos(a) * math.cos(cone1))
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    # At the pitch point, the relative velocity runs along the tooth trace.
    # Resolve that direction into circumferential and cone-generator components.
    x, y, z = -pinion * sa, pinion * ca - driven * cb/q, driven * sb/q
    slope1 = (-sa*x + ca*y)/(math.sin(cone1)*(ca*x + sa*y) + math.cos(cone1)*z)
    slope2 = (-cb*y + sb*z)/(math.cos(cone2)*x + math.sin(cone2)*(sb*y + cb*z))
    scale = math.hypot(1, slope2)
    pinion *= scale
    driven *= scale
    offset = driven * sb - pinion * sa
    for r, t, slope in [(pinion, DRIVER, slope1), (driven, wheel, slope2)]:
        assert math.isclose(2*r/t/math.hypot(1, slope), 1)
    return (offset, (pinion, driven*cb, cone1, slope1, a),
            (driven, pinion*ca, cone2, slope2, math.pi - b + math.pi/wheel))


def length(x):
    return f'({x:.12f} * Module)'


def blank(p, name, radius, position, cone):
    s, c = math.sin(cone), math.cos(cone)
    bore = name + 'Bore'
    hub = bore + '/2 + 1.65 * Module'

    def boundary(sign, height):
        r = length(radius + height*c)
        z = length(position - height*s)
        return f'{r} + ({sign*s/2:.12f} * FaceWidth)', f'{z} + ({sign*c/2:.12f} * FaceWidth)'

    heel, back = boundary(1, -1.7)
    toe, front = boundary(-1, -1.7)
    outline = [
        (bore + '/2 + Chamfer', front),
        (toe, front), boundary(-1, .78), boundary(1, .78), (heel, back),
        (hub, back), (hub, back + ' + HubLength - Chamfer'),
        (hub + ' - Chamfer', back + ' + HubLength'),
        (bore + '/2 + Chamfer', back + ' + HubLength'),
        (bore + '/2', back + ' + HubLength - Chamfer'),
        (bore + '/2', front + ' + Chamfer'),
    ]
    p.add('sketch.create', name=name + ' blank profile', plane='XZ')
    p.add('sketch.line', closed=True, points=[[r, f'-({z})'] for r, z in outline])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name=name + ' blank', axis='Z', operation='new', body_name=name)


def teeth(p, name, count, radius, position, cone, slope):
    s, c = math.sin(cone), math.cos(cone)
    sections = []
    # Three sections follow a constant-angle spiral. The section origins
    # remain tied to Module and clear both ends of the working face.
    for i, h in enumerate((-3.1, 0, 3.1)):
        r = radius + h*s
        azimuth = slope/s * math.log(r/radius)
        ca, sa = math.cos(azimuth), math.sin(azimuth)
        plane = dict(origin=[length(r*ca), length(r*sa), length(position + h*c)],
                     x_dir=[-sa, ca, 0], y_dir=[-c*ca, -c*sa, s])
        label = name + ' space ' + str(i+1)
        p.add('sketch.create', name=label, plane=plane)
        # A tapered trapezoidal tooth space, relieved for layout work.
        flank = []
        for depth in (-1.12, 1.18):
            half = (.92 + .35*depth) * math.hypot(1, slope) * r/radius
            flank.append((half, -depth*r/radius))
        outline = flank + [(-x, y) for x, y in reversed(flank)]
        p.add('sketch.line', closed=True, points=[[length(x), length(y)] for x, y in outline])
        p.add('sketch.solve')
        p.add('sketch.finish')
        sections.append({'sketch': label})
    gap = name + ' spiral space'
    p.add('solid.loft', name=gap, operation='cut', sections=sections, targets=[name])
    p.add('solid.pattern.circular', name=name + ' teeth', features=[gap], axis='Z', count=count)


def build(module, wheel, width=4):
    offset, pinion, driven = design(wheel)
    p = Part(Module=module, FaceWidth=f'{width} * Module', DriverBore='4 * Module',
             DrivenBore='6 * Module', HubLength='2 * Module', Chamfer='.15 * Module')
    p.add('parameters.add', name='ShaftOffset', expression=length(offset))
    p.add('parameters.add', name='DriveAngle', expression='0 deg', unit='deg', favorite=True)
    for name, count, (r, z, cone, slope, phase) in [
            ('Driver', DRIVER, pinion), ('Driven', wheel, driven)]:
        blank(p, name, r, z, cone)
        teeth(p, name, count, r, z, cone, slope)
        if name == 'Driven':
            p.add('solid.move', name='Cross axis', bodies=[name], axis=[0,1,0], angle='90 deg')
            p.add('solid.move', name='Output rotation', bodies=[name], axis=[1,0,0],
                  angle=f'{math.degrees(phase):.12f} deg - DriveAngle * {DRIVER} / {wheel}')
            p.finish(name, STEEL)
        else:
            p.add('solid.move', name='Input rotation and offset', bodies=[name],
                  translate=[0,'ShaftOffset',0], axis=[0,0,1],
                  angle=f'{math.degrees(phase):.12f} deg + DriveAngle')
            p.finish(name, '#c99d64')
    return p


def verify(path, m, wheel, width, edit=False):
    offset, pinion, driven = design(wheel)
    names = {'Driver': (2, DRIVER, pinion), 'Driven': (0, wheel, driven)}
    args = []
    bores = {'Driver': 4*m, 'Driven': 6*m}
    if edit:
        m += .1
        width += .5
        bores = {body: bore + 1 for body, bore in bores.items()}
        for key, val in [('Module', m), ('FaceWidth', width),
                         ('DriverBore', bores['Driver']), ('DrivenBore', bores['Driven'])]:
            args += ['--param', f'{key}={val:g} mm']
    report = json.loads(subprocess.check_output([CLI, 'eval', path, *args]))
    checks = [{'command': 'model.faces', 'params': {'body': name}} for name in names]
    for k in range(8):
        if k == 1:
            checks.append({'command': 'parameters.change', 'params': {
                'name': 'DriveAngle', 'expression': f'{360 / (8*DRIVER)} deg'}})
        elif k:
            # Rigidly advance the already rebuilt model and inspect the next pose.
            checks.append({'command': 'solid.move', 'params': dict(
                bodies=['Driver'], axis=[0, 0, 1], origin=[0, 'ShaftOffset', 0], angle=360/(8*DRIVER))})
            checks.append({'command': 'solid.move', 'params': dict(
                bodies=['Driven'], axis=[1, 0, 0], angle=-360/(8*wheel))})
        checks.append({'command': 'inspect.interference', 'params': {}})
    driver_faces, driven_faces, *_ = run(checks, '--in', path, *args)
    assert report['body_count'] == 2
    assert not any(f['error'] or f['warning'] for f in report['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    for body in report['bodies']:
        name = body['name']
        axis, count, (_, z, cone, _, _) = names[name]
        assert body['closed'] and body['material'] == 'Steel'
        assert body['face_types']['cone'] == count + 5
        low = (z - .78 * math.sin(cone))*m - width*math.cos(cone)/2
        high = (z + 1.7 * math.sin(cone) + 2)*m + width*math.cos(cone)/2
        assert abs(body['bbox']['min'][axis] - low) < .001
        assert abs(body['bbox']['max'][axis] - high) < .001
        faces = driver_faces if name == 'Driver' else driven_faces
        walls = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        assert any(abs(2*w['radius'] - bores[name]) < .001 for w in walls)
        for wall in walls:
            assert abs(wall['axis'][axis]) > .999
            assert abs(wall['origin'][1] - (m*offset if name == 'Driver' else 0)) < .001
            assert abs(wall['origin'][2-axis]) < .001


def generate():
    item = FOLDER/'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module in (2, 1.5):
        for wheel in (32, 24):
            for scale in (4, 3):
                width = scale*module
                key = f'm{module:g}-z{DRIVER}-z{wheel}-w{width:g}'.replace('.', 'p')
                title = f'Hypoid gear pair M{module:g} Z{DRIVER}-{wheel} W{width:g}'
                target = FOLDER / ('model.sc' if len(rows) == 2 else f'variants/{key}.sc')
                with tempfile.TemporaryDirectory() as tmp:
                    raw = Path(tmp) / f'{title}.sc'
                    compact = Path(tmp) / 'compact.sc'
                    p = build(module, wheel, scale)
                    p.add('inspect.interference')
                    run(p.steps, '--save', raw)
                    compact_model(raw, compact)
                    verify(compact, module, wheel, width)
                    verify(compact, module, wheel, width, edit=True)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(compact, target)
                print('Checked', key, flush=True)
                offset, pinion, driven = design(wheel)
                rows.extend([
                    f'  - id: {key}',
                    '    options:',
                    f'      Module: {module:g} mm',
                    f'      Ratio: "{wheel/DRIVER:g}:1"',
                    f'      Face width: {width:g} mm',
                    '    specs:',
                    f'      Input teeth: "{DRIVER}"',
                    f'      Output teeth: "{wheel}"',
                    f'      Shaft offset: {offset*module:.6f} mm',
                    '      Shaft angle: 90°',
                    '      Module basis: Mean normal',
                    f'      Input pitch diameter: {2*pinion[0]*module:.3f} mm',
                    f'      Output pitch diameter: {2*driven[0]*module:.3f} mm',
                    f'      Input spiral angle: {math.degrees(math.atan(pinion[3])):.2f}°',
                    f'      Output spiral angle: {math.degrees(math.atan(driven[3])):.2f}°',
                    '      Material: Steel',
                    '    seat:',
                    f'      Input bore: {4*module:g} mm',
                    f'      Output bore: {6*module:g} mm',
                    f'      Hub extension: {2*module:g} mm',
                ])
    item.write_text('\n'.join(rows)+'\n')


if __name__ == '__main__':
    generate()

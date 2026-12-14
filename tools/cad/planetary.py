"""Build and exercise a fixed-ring planetary spur stage in SolidCraft."""
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from motion import CLI, ROOT, Part, compact_model, run, validate_size

FOLDER = ROOT / 'gear-drives' / 'planetary-gear-set'
PLANET = 18
FLANK = 8


def center(radius, i, offset=0):
    a = math.tau * i / 3 + offset
    return [radius * math.cos(a), radius * math.sin(a), 0]


def stage(module, sun, ring, radius, *, width=None, sun_bore=None, planet_bore=None):
    planet = (ring - sun) // 2
    width = 6 * module if width is None else width
    part = Part(FaceWidth=width, SunBore=8*module if sun_bore is None else sun_bore,
                PlanetBore=6*module if planet_bore is None else planet_bore)
    wheels = [('Ring', ring, '#818fa2'), ('Sun', sun, '#e2a454'), ('Planet', planet, '#c3ccd7')]
    # The generated annulus has two extrusions. Tie both and each external
    # wheel to the same face width before making the separate shaft cuts.
    for name, teeth, _ in wheels:
        opts = dict(internal=True, rim_thickness=3*module) if name == 'Ring' else {}
        part.add('gear.insert', name=name, module=module, teeth=teeth, pressure_angle=20,
                 backlash=.04*module, flank_points=FLANK, face_width=width, **opts)
    part.add('parameters.change', changes={f'd{i}': 'FaceWidth' for i in range(1, 5)})
    for i, (name, teeth, color) in enumerate(wheels, 1):
        part.add('component.activate', component=name)
        if name == 'Ring':
            part.add('sketch.constraint.fix', sketch='Sketch1', fixed=True, entities=['c1'])
        # Only external teeth whose roots start below the base circle
        # have a straight extension at the foot of each involute.
        extension = name != 'Ring' and 1 - 2.5 / teeth < math.cos(math.radians(20))
        count = 2 * teeth * (FLANK + extension)
        part.add('sketch.constraint.fix', sketch=f'Sketch{i+1}', fixed=True,
                 entities=[f'p{j+1}' for j in range(count)])
        body = name + ' gear'
        part.add('body.rename', body=f'Body{i}', name=body)
        if name != 'Ring':
            part.bore('FaceWidth', name + 'Bore', targets=[body])
        part.finish(body, color)
        part.add('component.activate', component='root')

    # At +X the outer planet tooth meets a gap in the ring. Its opposite
    # side has a tooth for an even count and a gap for an odd count.
    # When (sun + planet) is a multiple of three, the remaining two
    # planet centers need the same world tooth phase as the first.
    part.add('occurrence.ground', occurrence='Ring:1', grounded=True)
    if planet % 2 == 0:
        part.add('occurrence.move', occurrence='Sun:1', axis=[0, 0, 1], angle=math.pi/sun)
    for _ in range(2):
        part.add('occurrence.copy', occurrence='Planet:1')
    for i in range(3):
        part.add('occurrence.move', occurrence=f'Planet:{i+1}', translate=center(radius, i))

    # The virtual carrier supplies three orbiting pin axes, with no plates or pins.
    part.add('component.create', name='Carrier', virtual=True)
    part.add('joint.as_built', type='revolute', name='Input', a='Ring:1', b='Sun:1')
    part.add('joint.as_built', type='revolute', name='Output', a='Ring:1', b='Carrier:1')
    part.add('joint.motion_link', a='Input', b='Output', ratio=sun/(sun+ring))
    for i in range(1, 4):
        part.add('joint.as_built', type='revolute', name=f'Spin {i}', a='Carrier:1', b=f'Planet:{i}')
        part.add('joint.motion_link', a='Output', b=f'Spin {i}', ratio=-ring/planet)
    part.add('joint.solve')
    part.add('inspect.interference')
    return part


def verify(model, module, sun, ring, radius, edit):
    args = ['--in', model]
    for name, value in [('FaceWidth', 6), ('SunBore', 8), ('PlanetBore', 6)]:
        if edit:
            args.extend(['--param', f'{name}={value*module+1} mm'])
    report = json.loads(subprocess.check_output([CLI, 'eval', *args]))
    width = 6*module + edit
    validate_size(report, module*(ring+8.5), width, 5)
    assert all(not f['error'] and not f['warning'] for f in report['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    tests = Part()
    for body in report['bodies']:
        assert abs(body['bbox']['min'][2]) < .001 and abs(body['bbox']['max'][2]-width) < .001
        if body['name'] != 'Ring gear':
            tests.add('model.faces', body=body['name'])
    # One ring pitch of carrier travel covers one mesh cycle. Check
    # interference and the actual world transforms at each sample.
    angles = [i * (360/ring) * (1 + ring/sun) / 8 for i in range(9)]
    for angle in angles:
        tests.add('joint.drive', joint='Input', value=angle)
        tests.add('inspect.interference')
        tests.add('component.list')
    results = run(tests.steps, *args)
    axes = [[0, 0, 0]] + [center(radius, i) for i in range(3)]
    for i, (faces, axis) in enumerate(zip(results[:4], axes, strict=True)):
        diameter = (6 if i else 8)*module + edit
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        assert any(abs(2*c['radius'] - diameter) < .001 and abs(c['axis'][2]) > .999
                   and math.dist(c['origin'][:2], axis[:2]) < .001 for c in cylinders)
    for j, angle in enumerate(angles):
        drive, fit, tree = results[4+3*j:7+3*j]
        assert not drive['errors'] and not drive['conflicts'] and fit['checked'] == 5
        poses = {c['name']: c['transform'] for c in tree['components'][0]['children']}
        orbit = math.radians(angle) / (1 + ring/sun)
        for i in range(3):
            pose = poses[f'Planet:{i+1}']
            assert math.dist(pose[3][:3], center(radius, i, orbit)) < .001
            assert abs(math.atan2(pose[0][1], pose[0][0]) - orbit * (1 - ring/PLANET)) < 1e-7


def main():
    metadata = FOLDER / 'item.yml'
    rows = [metadata.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module in (1, 2):
        for sun in (18, 24):
            ring = sun + 2 * PLANET
            radius = module * (sun + PLANET) / 2
            assert not (ring + sun) % 3 and not PLANET % 2 and not PLANET % 3 and not sun % 3
            assert math.sqrt(3) * radius > module * (PLANET + 2)
            key = f'm{module}-s{sun}-p{PLANET}-r{ring}'
            output = FOLDER / ('model.sc' if (module, sun) == (1, 18) else f'variants/{key}.sc')
            part = stage(module, sun, ring, radius)
            with tempfile.TemporaryDirectory() as tmp:
                raw, model = Path(tmp) / f'Planetary {key}.sc', Path(tmp) / 'compact.sc'
                solve, fit = run(part.steps, '--save', raw)[-2:]
                assert not solve['errors'] and not solve['conflicts'] and fit['checked'] == 5
                compact_model(raw, model)
                for edit in (0, 1):
                    verify(model, module, sun, ring, radius, edit)
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(model, output)
            print(f'Checked {key}', flush=True)
            rows.extend([
                f'  - id: {key}',
                '    options:',
                f'      Module: {module} mm',
                f'      Sun teeth: "{sun}"',
                '    specs:',
                f'      Ratio: "{1+ring/sun:g}:1"',
                '      Input: Sun',
                '      Output: Carrier',
                '      Fixed member: Ring',
                '      Planets: 3',
                f'      Planet teeth: "{PLANET}"',
                f'      Ring teeth: "{ring}"',
                '      Pressure angle: 20°',
                f'      Face width: {6*module} mm',
                f'      Outside diameter: {(ring+8.5)*module:g} mm',
                '      Material: Steel',
                '    seat:',
                f'      Sun bore: {8*module} mm',
                f'      Planet bore: {6*module} mm',
                f'      Planet pin circle: {2*radius:g} mm',
                '      Pin spacing: 120°',
            ])
    metadata.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main()

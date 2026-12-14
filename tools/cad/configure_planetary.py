"""Build the fixed-ring library models with native ratio and sizing controls."""
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
import tempfile
import zipfile

from motion import Part, compact_model, run, validate_size
from planetary import FLANK, FOLDER, PLANET, center


# Three identical 18-tooth planets. Each supported sun + planet sum is
# divisible by 3 and the center spacing clears adjacent planet tips.
SUNS = (18, 24, 30, 36)
DEPTH = 'FaceWidth / (Module / 1 mm)'


def ratio(sun):
    return 2 + 2 * PLANET / sun


def parameters(preferred):
    part = Part()
    for name, value, unit, comment in (
        ('Ratio', f'{ratio(preferred):g}', '', 'Input turns per carrier turn. Choose 3, 3.2, 3.5 or 4.'),
        ('Module', '1 mm', 'mm', 'Tooth module and pin spacing. Check shaft clearances after a change.'),
        ('FaceWidth', '6 mm', 'mm', 'Axial width of all five gears.'),
        ('SunBore', '8 mm', 'mm', 'Input shaft diameter.'),
        ('PlanetBore', '6 mm', 'mm', 'Common pin diameter of the three planets.'),
    ):
        part.add('parameters.add', name=name, expression=value, unit=unit, favorite=True, comment=comment)
    part.add('parameters.add', name='SunTeeth', expression='36 / (Ratio - 2)', unit='')
    part.add('parameters.add', name='RingTeeth', expression='SunTeeth + 36', unit='')
    part.add('parameters.add', name='OrbitRadius', expression='(SunTeeth + 18) * Module / 2')
    return part


def insert(part, name, teeth, **kwargs):
    part.add('gear.insert', name=name, module=1, teeth=teeth, pressure_angle=20,
             backlash=.04, flank_points=FLANK, face_width=6, **kwargs)


def finish(part, name, teeth, body_id, sketch_id, label):
    component = name if name == 'Planet' else f'{name}{teeth}'
    part.add('component.activate', component=component)
    if name == 'Ring':
        part.add('sketch.constraint.fix', sketch=f'Sketch{sketch_id-1}', fixed=True, entities=['c1'])
    points = 2 * teeth * (FLANK + (name != 'Ring'))
    part.add('sketch.constraint.fix', sketch=f'Sketch{sketch_id}', fixed=True,
             entities=[f'p{j+1}' for j in range(points)])
    part.add('body.rename', body=f'Body{body_id}', name=label)
    # The sketch is a unit-module outline. Compensate the extrusion depth
    # before scaling, and make the independent bore only after scaling.
    part.add('solid.scale', bodies=[label], factor='Module / 1 mm', name=f'{component} module')
    if name != 'Ring':
        part.cylinder(f'{component} bore', f'{name}Bore', 'FaceWidth + 2 mm', -1, 'cut', targets=[label])
    part.finish(label, {'Ring': '#818fa2', 'Sun': '#e2a454', 'Planet': '#c3ccd7'}[name])
    part.add('component.activate', component='root')


def train(preferred):
    part = parameters(preferred)
    for i, sun in enumerate(SUNS):
        ring = sun + 2 * PLANET
        insert(part, f'Ring{ring}', ring, internal=True, rim_thickness=3)
        insert(part, f'Sun{sun}', sun)
        # Each pair introduces three extrusions, two scales and a cylinder
        # (two dimensions), plus three sketches and two new bodies.
        part.add('parameters.change', changes={f'd{7*i+j}': DEPTH for j in (1, 2, 3)})
        finish(part, 'Ring', ring, 2*i+1, 3*i+2, 'Ring gear' if sun == preferred else f'Ring gear Z{ring}')
        finish(part, 'Sun', sun, 2*i+2, 3*i+3, 'Sun gear' if sun == preferred else f'Sun gear Z{sun}')
        features = [name+str(3*i+j) for j in (1, 2, 3) for name in ('Sketch', 'Extrude')]
        features.extend([f'Ring{ring} module', f'Sun{sun} module', f'Sun{sun} bore'])
        part.add('timeline.group', name=f'S{sun} R{ring}', features=features)
    insert(part, 'Planet', PLANET)
    part.add('parameters.change', name=f'd{7*len(SUNS)+1}', expression=DEPTH)
    finish(part, 'Planet', PLANET, 2*len(SUNS)+1, 3*len(SUNS)+1, 'Planet gear')

    # Only one pair is solid. The alternative suns retain their relative
    # tooth phase on the same input shaft even when a row is switched.
    for sun in SUNS:
        part.add('occurrence.ground', occurrence=f'Ring{sun+2*PLANET}:1', grounded=True)
        part.add('occurrence.move', occurrence=f'Sun{sun}:1', axis=[0, 0, 1], angle=math.pi/sun)
    for _ in range(2):
        part.add('occurrence.copy', occurrence='Planet:1')
    part.add('component.create', name='Carrier', virtual=True)
    driver = f'Sun{preferred}:1'
    part.add('joint.as_built', type='revolute', name='Input', a='root', b=driver)
    for sun in SUNS:
        if sun != preferred:
            part.add('joint.as_built', type='rigid', name=f'Sun{sun} phase', a=driver, b=f'Sun{sun}:1')
    part.add('joint.as_built', type='revolute', name='Output', a='root', b='Carrier:1')
    part.add('joint.gear', a='Input', b='Output', ra='SunTeeth * Module',
             rb='(SunTeeth + RingTeeth) * Module', internal=True)
    axis = dict(point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])
    for i in range(3):
        name = f'Spin {i+1}'
        part.add('joint.create', type='revolute', name=name, flip=True, angle=0,
                 a=dict(occurrence='Carrier:1', **axis), b=dict(occurrence=f'Planet:{i+1}', **axis),
                 offset_x=f'OrbitRadius * cos({120*i} deg)', offset_y=f'OrbitRadius * sin({120*i} deg)')
        part.add('joint.gear', a='Output', b=name, ra='RingTeeth * Module', rb='18 * Module')
    part.add('component.activate', component='root')
    part.add('joint.solve')
    return part


def title(sun, module, width):
    return f'{ratio(sun):g}:1 · m{module:g} · {width:g} mm'


def configure(preferred, native):
    with zipfile.ZipFile(native) as archive:
        groups = json.loads(archive.read('document.json'))['timeline_groups']
    choices = list(zip(SUNS, groups, strict=True))
    part = Part()
    part.add('timeline.suppress', groups=[g['id'] for s, g in choices if s != preferred], suppressed=True)
    part.add('config.configure', params=['Ratio', 'Module', 'FaceWidth', 'SunBore', 'PlanetBore'])
    part.add('config.row', name='Default', rename=title(preferred, 1, 6))
    rules = [dict(id='ratios', name='Supported reductions', condition=dict(type='always'),
                  effect=dict(type='allow_parameter_values', parameter='Ratio',
                              expressions=[f'{ratio(s):g}' for s in SUNS]), enforce_on_edit=True)]
    for sun, group in choices:
        assert group['name'] == f'S{sun} R{sun+36}' and len(group['features']) == 9
        for feature in group['features']:
            for op, suppress in [('ne', True), ('eq', False)]:
                rules.append(dict(id=f'f{feature}{op}', name=f"{group['name']} F{feature} {op}",
                                  condition=dict(type='parameter', parameter='Ratio',
                                                 operator=op, expression=f'{ratio(sun):g}'),
                                  effect=dict(type='drive_suppression', feature=feature, value=suppress)))
    part.add('config.rule', rules=rules)
    part.add('inspect.interference')
    return part


def add_sizes(source, target):
    # The CLI-authored table has one active row and its validated rules.
    # Add the remaining presets together without rebuilding on every insert.
    with zipfile.ZipFile(source) as archive:
        doc = json.loads(archive.read('document.json'))
        container = archive.read('container.json')
    assert doc['format'] == 'solidcraft/90'
    table = doc['configs']
    assert [c['param'] for c in table['columns']] == ['Ratio', 'Module', 'FaceWidth', 'SunBore', 'PlanetBore']
    active = table['active']
    rows = table['rows']
    for sun in SUNS:
        for module in (1, 1.5, 2, 2.5, 3):
            for width in (6*module, 6*module + 2):
                label = title(sun, module, width)
                if label == active:
                    continue
                cells = [f'{ratio(sun):g}', f'{module:g} mm', f'{width:g} mm',
                         f'{module*8:g} mm', f'{module*6:g} mm']
                rows.append(dict(id=doc['next_id'], name=label, cells=cells))
                doc['next_id'] += 1
    table['row_identities'] = {str(r['id']): int.from_bytes(sha256(r['name'].encode()).digest()[:6], 'big')
                               for r in rows}
    with zipfile.ZipFile(target, 'w') as archive:
        data = json.dumps(doc, sort_keys=True, separators=(',', ':'))
        for name, value in [('document.json', data), ('container.json', container)]:
            archive.writestr(zipfile.ZipInfo(name), value, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify(model, sun, module, width, *, edit=False):
    ring, radius = sun + 2*PLANET, module * (sun + PLANET) / 2
    tests = Part()
    if edit:
        tests.add('parameters.change', changes={'Module': f'{module:g} mm', 'Ratio': f'{ratio(sun):g}',
                                               'FaceWidth': f'{width:g} mm', 'SunBore': '10 mm',
                                               'PlanetBore': '8 mm'})
    tests.add('config.table')
    tests.add('inspect.measure')
    tests.add('inspect.holes')
    tests.add('joint.list')
    angles = [i * 360 / ring * ratio(sun) / 8 for i in range(9)]
    for angle in angles:
        tests.add('joint.drive', joint='Input', value=angle)
        tests.add('inspect.interference')
        tests.add('component.list')
    table, measure, holes, joints, *samples = run(tests.steps, '--in', model)[int(edit):]
    assert len(table['rows']) == len(SUNS) * 10
    if not edit:
        assert table['matches'] and table['active'] == title(sun, module, width)
        assert {body['name'].split(' (')[0] for body in measure['bodies']} == {'Ring gear', 'Sun gear', 'Planet gear'}
    validate_size(measure, (ring + 8.5) * module, width, 5)
    for i, expected in enumerate([1 / ratio(sun)] + [-ring / PLANET] * 3):
        assert math.isclose(joints['links'][i]['ratio'], expected)
    assert len(holes['holes']) == 4
    for i, axis in enumerate([[0, 0, 0]] + [center(radius, j) for j in range(3)]):
        bore = (8 if i else 10) if edit else (6 if i else 8) * module
        assert any(abs(h['diameter'] - bore) < .001 and math.dist(h['center'][:2], axis[:2]) < .001
                   and h['through'] and abs(h['depth'] - width) < .001 for h in holes['holes'])
    for j, angle in enumerate(angles):
        drive, fit, tree = samples[j*3:(j+1)*3]
        assert not drive['errors'] and not drive['conflicts'] and fit['checked'] == 5
        poses = {c['name']: c['transform'] for c in tree['components'][0]['children']}
        orbit = math.radians(angle) / ratio(sun)
        for i in range(3):
            pose = poses[f'Planet:{i+1}']
            assert math.dist(pose[3][:3], center(radius, i, orbit)) < .001
            assert abs(math.atan2(pose[0][1], pose[0][0]) - orbit * (1 - ring/PLANET)) < 1e-7


def variants(master, preferred, folder):
    outputs = []
    for module in (1, 2):
        for wide in (False, True):
            width = 6 * module + 2 * wide
            key = f'm{module}-s{preferred}-p18-r{preferred+36}' + ('-wide' if wide else '')
            relative = Path('model.sc') if key == 'm1-s18-p18-r54' else Path('variants') / (key + '.sc')
            raw = folder / f'Planetary {key}.sc'
            model = folder / relative
            model.parent.mkdir(parents=True, exist_ok=True)
            selection = Part()
            selection.add('config.activate', row=title(preferred, module, width), refuse_failures=True)
            run(selection.steps, '--in', master, '--save', raw)
            compact_model(raw, model)
            verify(model, preferred, module, width)
            print(f'Checked {key}', flush=True)
            outputs.append(relative)
    return outputs


def main():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        outputs = []
        for preferred in (18, 24):
            native, master = folder / 'train.sc', folder / 'config.sc'
            run(train(preferred).steps, '--save', native)
            run(configure(preferred, native).steps, '--in', native, '--save', folder/'base.sc')
            add_sizes(folder/'base.sc', master)
            outputs.extend(variants(master, preferred, folder))
            for sun in SUNS:
                verify(master, sun, 1.75, 10.5, edit=True)
        for relative in outputs:
            shutil.copyfile(folder / relative, FOLDER / relative)


if __name__ == '__main__':
    main()

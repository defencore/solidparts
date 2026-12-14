"""Build the PIVOT family in a clean, headless SolidCraft session.

Each component is authored once. Replaying the same features in its parent
keeps each download self-contained without local references to other files.
Run from the repository root with Python 3 and solidcraft-cli available.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

CLI = os.getenv('SOLIDCRAFT_CLI') or shutil.which('solidcraft-cli') or '/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli'
CATALOG = Path(__file__).resolve().parents[2] / 'catalog' / 'mechanisms'
# Component numbers are relative to the PIVOT.01.00 project.
PARTS = {
    0: ('pivot-lever', 'Pivot lever', (1, 2, 10)),
    1: ('pivot-base', 'Pivot base', ()),
    2: ('pivot-pin', 'Headed pivot pin', ()),
    10: ('pivot-rotor', 'Bushed lever', (11, 12)),
    11: ('pivot-arm', 'Slotted lever arm', ()),
    12: ('pivot-bushing', 'Flanged pivot bushing', ()),
}
# Z = 0 is the thrust face of the pedestal. All six files retain that datum.
PARAMS = {
    'pinDiameter': (10, [1, 2, 12]),
    'plateLength': (56, [1]),
    'plateWidth': (44, [1]),
    'plateThickness': (8, [1, 2]),
    'holeInset': (8, [1]),
    'bearingOD': (14, [11, 12]),
    'bondGap': (0.06, [11]),
    'diametralPlay': (0.1, [12]),
    'flangeThickness': (2, [11, 12, 2]),
    'bearingLength': (12, [11, 12, 2]),
    'endPlay': (0.2, [2]),
    'eyePitch': (60, [11]),
    'eyeBore': (8.1, [11]),
}


def code(number):
    return f'PIVOT.01.00.{number:03}'


def tree(number):
    yield number
    for child in PARTS[number][2]:
        yield from tree(child)


def features(number):
    commands = []

    def add(command, **params):
        commands.append({'command': command, 'params': params})

    def chamfer(body, name, distance, *edges):
        add('solid.chamfer', name=name, body=body, distance=distance, edges=edges)

    def finish(body, material, color):
        add('material.assign', bodies=[body], material=material)
        add('appearance.assign', bodies=[body], color=color,
            pbr=dict(metallic=0.82, roughness=0.31, dielectric_ior=1.5))

    def pedestal():
        body = 'Pedestal'
        add('solid.box', name='Base stock', body_name=body, length='plateLength',
            width='plateWidth', height='plateThickness',
            corner=['-plateLength/2', '-plateWidth/2', '-plateThickness - 4 mm'])
        add('solid.fillet', body=body, radius=5, name='Base corners',
            edges=[[x, y, -8] for x in [-28, 28] for y in [-22, 22]])
        chamfer(body, 'Base perimeter', 0.6, [0, 22, -4], [0, 22, -12])
        add('solid.cylinder', name='Thrust land', base=[0, 0, -4],
            diameter=24, height=4, operation='join')
        chamfer(body, 'Land edge', 0.5, [12, 0, 0])
        add('solid.hole', name='Pin seat', diameter='pinDiameter', position=[0, 0, 0])
        chamfer(body, 'Pin lead', 0.35, [5, 0, 0])
        add('solid.hole', name='M5 socket screw seat', type='counterbore',
            diameter=5.5, cb_diameter=10, cb_depth=5.4,
            position=['plateLength/2 - holeInset', 'plateWidth/2 - holeInset', -4])
        add('solid.pattern.rectangular', name='Four mounting points',
            features=['M5 socket screw seat'], dir1=[-1, 0, 0], count1=2,
            spacing1='plateLength - 2*holeInset', dir2=[0, -1, 0],
            count2=2, spacing2='plateWidth - 2*holeInset')
        finish(body, 'Steel', '#a8b3bf')

    def spindle():
        body = 'Spindle'
        shoulder = 'flangeThickness + bearingLength + endPlay'
        add('solid.cylinder', name='Journal', body_name=body, diameter='pinDiameter',
            base=[0, 0, '-plateThickness - 3.7 mm'],
            height=shoulder + ' + plateThickness + 3.7 mm')
        add('solid.cylinder', name='Retaining head', diameter=18, height=3,
            base=[0, 0, shoulder], operation='join')
        chamfer(body, 'Spindle lead', 0.5, [5, 0, -11.7])
        chamfer(body, 'Head rim', 0.5, [9, 0, 17.2], [9, 0, 14.2])
        finish(body, 'Stainless Steel', '#c4c8d1')

    def bushing():
        body = 'Plain bearing'
        add('solid.cylinder', name='Thrust flange', body_name=body, diameter=20,
            height='flangeThickness')
        add('solid.cylinder', name='Bearing sleeve', base=[0, 0, 'flangeThickness'],
            height='bearingLength', diameter='bearingOD', operation='join')
        add('solid.hole', name='Running bore', diameter='pinDiameter + diametralPlay',
            position=[0, 0, 'flangeThickness + bearingLength'])
        chamfer(body, 'Bearing leads', 0.3, [5.05, 0, 0], [5.05, 0, 14], [7, 0, 14])
        chamfer(body, 'Flange edges', 0.2, [10, 0, 0], [10, 0, 2])
        finish(body, 'Brass', '#d9a352')

    def lever():
        body = 'Lever'
        hub_top = 'flangeThickness + bearingLength'
        add('solid.box', name='Lever web', body_name=body, length='eyePitch', width=18,
            height='bearingLength - 4 mm', corner=[0, -9, 'flangeThickness + 2 mm'])
        chamfer(body, 'Web bevel', 0.6,
                *[[30, y, z] for y in [-9, 9] for z in [4, 12]])
        add('solid.cylinder', name='Pivot hub', diameter=26, height='bearingLength',
            base=[0, 0, 'flangeThickness'], operation='join')
        add('solid.cylinder', name='Link eye', diameter=20, height='bearingLength - 2 mm',
            base=['eyePitch', 0, 'flangeThickness + 1 mm'], operation='join')
        chamfer(body, 'Hub edges', 0.6, [-13, 0, 14], [-13, 0, 2])
        chamfer(body, 'Eye edges', 0.5, [70, 0, 13], [70, 0, 3])
        add('solid.hole', name='Bearing seat', position=[0, 0, hub_top],
            diameter='bearingOD + 2*bondGap')
        add('solid.hole', name='Link bore', position=['eyePitch', 0, hub_top + ' - 1 mm'],
            diameter='eyeBore')
        chamfer(body, 'Bore leads', 0.4, [-7.06, 0, 14], [-7.06, 0, 2], [64.05, 0, 13], [64.05, 0, 3])
        add('solid.box', name='Lightening slot', length='eyePitch - 30 mm', width=8,
            height='bearingLength', corner=[17, -4, 'flangeThickness'], operation='cut')
        add('solid.fillet', name='Slot returns', radius=3.8, body=body,
            edges=[[x, y, 8] for x in [17, 47] for y in [-4, 4]])
        chamfer(body, 'Slot edges', 0.45, [30, 4, 12], [30, 4, 4])
        finish(body, 'Aluminum', '#31577a')

    def build(node, parent='root'):
        _, name, children = PARTS[node]
        if node == number:
            add('document.metadata.set', values=dict(
                part_number=code(node), description=name, project='PIVOT'))
        else:
            add('component.create', name=code(node), parent=parent, grounded=node in (1, 11) and parent == 'root')
            add('component.metadata.set', component=code(node), part_number=code(node),
                description=name, bom_type='purchased' if node == 12 else 'normal')
        if children:
            for child in children:
                build(child, 'root' if node == number else code(node))
        else:
            {1: pedestal, 2: spindle, 11: lever, 12: bushing}[node]()

    for name, (value, uses) in PARAMS.items():
        if set(uses).intersection(tree(number)):
            add('parameters.add', name=name, expression=f'{value} mm')
    build(number)
    if number in (0, 10):
        add('component.activate', component='root')
        if number == 0:
            add('joint.as_built', type='rigid', name='Retained pin', a=code(1), b=code(2))
            add('joint.rigid_group', occurrences=[code(10), code(11), code(12)])
            add('joint.as_built', type='revolute', name='Pivot', a=code(1), b=code(10),
                at=dict(occurrence=code(1), point=[0, 0, 0], z=[0, 0, 1]))
            add('motion.study', name='One revolution', steps=72,
                keys=[dict(joint='Pivot', points=[[0, 0], [72, 360]])])
        else:
            add('joint.as_built', type='rigid', name='Seated bearing', a=code(11), b=code(12))
        add('inspect.interference')
        add('joint.list')
        add('assembly.bom', levels='all')
    add('inspect.holes')
    add('inspect.measure')
    return commands


def run_commands(commands, *args):
    output = subprocess.check_output(
        [CLI, 'run', '-', '--param-check', 'strict', '--results', *args],
        input=json.dumps({'commands': commands}), text=True)
    results = json.loads(output)
    for step, delta in zip(commands, results, strict=True):
        if step['command'].startswith('solid.'):
            # A successful operation can still miss its intended target.
            assert not delta['warning'] and not delta['removed_bodies'], delta
            if target := step['params'].get('body_name'):
                assert delta['created_bodies'] == [target], delta
            else:
                assert not delta['created_bodies'] and len(delta['changed_bodies']) == 1, delta
    return results


def check_model(path, number, pitch=60, pin=10):
    """Reopen without a mesh cache and check the actual saved design."""
    checks = [{'command': 'inspect.measure'}, {'command': 'inspect.holes'}]
    if number in (0, 10):
        checks += [{'command': 'inspect.interference'}, {'command': 'joint.list'},
                   {'command': 'assembly.bom', 'params': {'levels': 'all'}}]
    if number == 0:
        checks += [
            {'command': 'motion.trace', 'params': dict(occurrence=code(11), point=[pitch, 0, 8],
                                                       study='One revolution', samples=5)},
            {'command': 'motion.interference', 'params': dict(study='One revolution', budget_s=180)},
        ]
    result = run_commands(checks, '--in', path)
    sizes = {'Lever': [pitch + 23, 26, 12], 'Plain bearing': [20, 20, 14],
             'Pedestal': [56, 44, 12], 'Spindle': [18, 18, 28.9]}
    dims = result[0]['bodies']
    assert len(dims) == sum(not PARTS[n][2] for n in tree(number))
    for body in dims:
        box = body['bbox']
        assert body['closed'] and body['volume_mm3'] > 0
        for i, target in enumerate(sizes[body['name']]):
            assert abs(box['max'][i] - box['min'][i] - target) < 0.001
    holes = result[1]['holes']
    expected = {1: [5.5] * 4 + [pin], 11: [14.12, 8.1], 12: [pin + 0.1]}
    assert sorted(round(h['diameter'], 4) for h in holes) == sorted(
        d for n in tree(number) for d in expected.get(n, []))
    if 1 in tree(number):
        pads = [h for h in holes if 'counterbore' in h]
        assert sorted(h['center'] for h in pads) == [[x, y, -4] for x in [-20, 20] for y in [-14, 14]]
        assert all(h['counterbore'] == {'depth': 5.4, 'diameter': 10} for h in pads)
    if 11 in tree(number):
        assert any(h['diameter'] == 8.1 and h['center'][:2] == [pitch, 0] for h in holes)
    if number in (0, 10):
        fit, joints, bom = result[2:5]
        assert not any(fit[k] for k in ('count', 'unchecked', 'budget_exceeded', 'truncated', 'pairs_not_checked'))
        assert not (joints['floating'] or joints['conflicts'] or joints['errors'])
        assert [j['dof'] for j in joints['dof']] == ([0] * 3 + ([1] * 3 if number == 0 else []))
        assert [row['part_number'] for row in bom['rows']] == [code(n) for n in tree(number) if n != number]
        assert bom['rows'][-1]['bom_type'] == 'purchased'
    if number == 0:
        trace, sweep = result[5:]
        assert sweep['clear'] and not sweep['truncated'] and sweep['samples'] == 73, sweep
        assert [list(map(round, p)) for p in trace['points']] == [
            [pitch, 0, 8], [0, pitch, 8], [-pitch, 0, 8], [0, -pitch, 8], [pitch, 0, 8]]


def generate(number, temp):
    folder = CATALOG / ('levers' if number in (0, 10) else 'lever-parts') / PARTS[number][0]
    folder.mkdir(exist_ok=True, parents=True)
    model = temp / 'default.sc'
    run_commands(features(number), '--save', model)
    pitch_driven = 11 in tree(number)
    param, sizes = ('eyePitch', [60, 50, 80, 100]) if pitch_driven else ('pinDiameter', [10, 8, 12])
    for size in sizes:
        source = model
        dest = folder / 'model.sc'
        if size != sizes[0]:
            source = temp / 'variant.sc'
            subprocess.run([CLI, 'run', '--in', model, '--param', f'{param}={size} mm',
                            '--save', source, '--quiet'], check=True)
            dest = folder / 'variants' / f'{size}mm.sc'
            dest.parent.mkdir(exist_ok=True)
        compact = temp / 'compact.sc'
        with ZipFile(source) as sc, ZipFile(compact, 'w') as out:
            for entry in sc.infolist():
                if not entry.filename.startswith('cache/'):
                    out.writestr(entry, sc.read(entry), compress_type=ZIP_DEFLATED, compresslevel=9)
        check_model(compact, number, **({'pitch': size} if pitch_driven else {'pin': size}))
        shutil.copyfile(compact, dest)
        print(f'Checked {dest.relative_to(CATALOG)}', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        for item in PARTS:
            generate(item, Path(temp))

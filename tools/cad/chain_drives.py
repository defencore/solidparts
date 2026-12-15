"""Generate editable roller chains and matching two-sprocket layouts."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from hardware import obround_profile
from motion import CLI, ROOT, STEEL, Part, compact_model, run


FAMILIES = {'roller-chain-drive': False, 'duplex-chain-drive': True}
INPUT = 12
BORES = {12.7: (12, 15), 9.525: (10, 12)}
# Full pitch chords in each wrap. The two straight runs share the
# remaining pitches equally to place the end pins on the sprockets.
WRAPS = {18: (6, 10), 24: (5, 13)}


def radius(teeth):
    return 0.5 / math.sin(math.pi / teeth)


def layout(teeth, count, wraps=None):
    a, b = wraps or WRAPS[teeth]
    straight = (count - a - b) // 2
    assert straight * 2 + a + b == count
    small, large = radius(INPUT), radius(teeth)
    alpha, beta = math.pi * (1 - a / INPUT), math.pi * b / teeth
    dx = math.sqrt(straight**2 - (large * math.sin(beta) - small * math.sin(alpha))**2)
    distance = dx + small * math.cos(alpha) - large * math.cos(beta)
    # +Z rotation carries a pin from the upper left contact around the input,
    # along the bottom to the output, then up and back along the top run.
    def arc(x, r, angle, z, n):
        return [complex(x, 0) + r * complex(math.cos(t), math.sin(t))
                for t in (angle + i * math.tau / z for i in range(n+1))]

    def run_between(start, end):
        return [start + (end-start)*i/straight for i in range(1, straight)]

    left = arc(0, small, alpha, INPUT, a)
    right = arc(distance, large, -beta, teeth, b)
    pins = left + run_between(left[-1], right[0]) + right + run_between(right[-1], left[0])
    assert len(pins) == count
    assert all(abs(abs(u-v)-1) < 1e-9 for u, v in zip(pins, pins[1:] + pins[:1]))
    return distance, alpha, -beta, pins


def sprocket(p, label, teeth, phase, offset, color, duplex, window_scale=0.7):
    name = label + ' sprocket'
    r = label + 'Radius'
    bore = label + 'Bore'
    p.add('parameters.add', name=r, expression=f'Pitch * {radius(teeth):.12g}')
    p.add('component.create', name=name, grounded=False)
    width = 'ToothWidth + RowPitch' if duplex else 'ToothWidth'
    p.cylinder(label + ' blank', f'2 * {r} + 0.44 * Pitch', width, f'-({width})/2', body_name=name)
    p.add('solid.cylinder', name=label + ' roller seat', operation='cut', targets=[name],
          base=[r + ' + 0.12 * Pitch', 0, '-HubWidth'], height='HubWidth * 2',
          diameter='0.9 * Pitch')
    p.add('solid.pattern.circular', name=label + ' teeth', features=[label + ' roller seat'],
          axis='Z', count=teeth)
    p.cylinder(label + ' hub', bore + ' + 0.62 * Pitch', 'HubWidth', '-HubWidth/2', 'join', targets=[name])
    p.cylinder(label + ' shaft bore', bore, 'HubWidth * 2', '-HubWidth', 'cut', targets=[name])
    # Keep six windows between the hub and the root land.
    p.add('solid.cylinder', name=label + ' window', operation='cut', targets=[name],
          base=[f'{r}/2 + {bore}/4', 0, '-HubWidth'], height='HubWidth * 2',
          diameter=f'({r} - {bore}/2 - 0.75 * Pitch) * {window_scale}')
    p.add('solid.pattern.circular', name=label + ' web', features=[label + ' window'], axis='Z', count=6)
    if duplex:
        inside, outside = bore + '/2 + 0.34 * Pitch', r + ' + Pitch'
        gap = '(RowPitch - ToothWidth)/2'
        p.add('sketch.create', name=label + ' recess profile', plane='XZ')
        p.add('sketch.line', closed=True, points=[
            [inside, gap], [inside, '-' + gap], [outside, '-' + gap], [outside, gap]])
        p.add('sketch.solve')
        p.add('sketch.finish')
        p.add('solid.revolve', name=label + ' central recess', axis='Z', operation='cut', targets=[name])
    p.finish(name, color)
    p.add('component.activate', component='root')
    p.add('occurrence.move', occurrence=name + ':1', space='world',
          axis=[0, 0, 1], angle=phase, translate=[offset, 0, 0])


def link(p, label, duplex):
    # Each component is one rigid link. Join its rollers (inner) or studs
    # (outer) to the two side plates, retaining clearance between components.
    inner = label == 'Inner'
    body = label + ' link'
    p.add('component.create', name=body)
    inside = 'InsideWidth/2' if inner else 'InsideWidth/2 + PlateThickness + 0.015 * Pitch'
    if duplex and not inner:
        inside += ' + RowPitch/2'

    def plate(which, offset):
        p.steps.extend(obround_profile(f'{label} {which} outline', 0, 'Pitch', 'Pitch * 0.8'))
        params = dict(body_name=body) if which == 'lower' else dict(operation='join', targets=[body])
        p.add('solid.extrude', name=f'{label} {which} plate', start_offset=offset,
              distance='PlateThickness', **params)

    plate('lower', f'-({inside}) - PlateThickness')
    half = 'InsideWidth/2 + PlateThickness/2' if inner else 'InsideWidth/2 + 2 * PlateThickness + 0.055 * Pitch'
    if duplex and not inner:
        half += ' + RowPitch/2'
    for i, x in enumerate([0, 'Pitch']):
        p.add('solid.cylinder', name=('Roller ' if inner else 'Pin ') + str(i+1), operation='join',
              diameter='Pitch * 0.6' if inner else 'PinDiameter',
              height=f'2 * ({half})', base=[x, 0, f'-({half})'], targets=[body])
    plate('upper', inside)
    if duplex and not inner:
        plate('middle', '-PlateThickness/2')
    if inner:
        for i, x in enumerate([0, 'Pitch']):
            p.add('solid.cylinder', name='Pin seat ' + str(i+1), operation='cut',
                  diameter='PinDiameter + 0.03 * Pitch', height='2 * Pitch',
                  base=[x, 0, '-Pitch'], targets=[body])
    p.finish(body, '#6d7a8a' if inner else '#414b58')
    p.add('component.activate', component='root')


def link_placements(count, duplex):
    for i in range(count):
        label = 'Outer' if i % 2 else 'Inner'
        if duplex and label == 'Inner':
            yield i, f'{label} link:{i//2 + 1}', '-RowPitch/2'
            yield i, f'{label} link:{i//2 + 1 + count//2}', 'RowPitch/2'
        else:
            yield i, f'{label} link:{i//2 + 1}', 0


def build(pitch, teeth, count, duplex, *, wraps=None, bores=None):
    distance, small, large, pins = layout(teeth, count, wraps)
    ib, ob = bores or BORES[pitch]
    p = Part(Pitch=pitch, InputBore=ib, OutputBore=ob, ToothWidth='0.42 * Pitch',
             InsideWidth='0.50 * Pitch', PlateThickness='0.095 * Pitch',
             PinDiameter='0.29 * Pitch', HubWidth='0.94 * Pitch')
    if duplex:
        p.add('parameters.add', name='RowPitch', expression='InsideWidth + 3 * PlateThickness + 0.04 * Pitch',
              favorite=True)
        p.add('parameters.change', name='HubWidth', expression='0.94 * Pitch + RowPitch')
    p.add('parameters.add', name='CenterDistance', expression=f'Pitch * {distance:.12g}')
    sprocket(p, 'Input', INPUT, small, 0, '#c39455', duplex)
    # On large wheels with small bores, preserve the webs between windows.
    scale = 0.45 if radius(teeth) * pitch > 2.5 * (pitch + ob) else 0.7
    sprocket(p, 'Output', teeth, large, 'CenterDistance', STEEL, duplex, scale)
    for label in ('Inner', 'Outer'):
        link(p, label, duplex)
        copies = count if duplex and label == 'Inner' else count//2
        for _ in range(copies - 1):
            p.add('occurrence.copy', occurrence=label + ' link:1')
    for i, name, z in link_placements(count, duplex):
        pin = pins[i]
        delta = pins[(i+1) % count] - pin
        p.add('occurrence.move', occurrence=name, space='world',
              translate=[f'Pitch * {v:.12g}' if abs(v) > 1e-10 else 0 for v in (pin.real, pin.imag)] + [z],
              axis=[0, 0, 1], angle=math.atan2(delta.imag, delta.real))
    p.add('component.list')
    p.add('inspect.interference')
    return p


def verify_pose(tree, pitch, teeth, count, duplex, steps=0):
    distance, driver, driven, pins = layout(teeth, count)
    children = tree['components'][0]['children']
    poses = {component['name']: component['transform'] for component in children}
    for name, angle, x, z in (('Input', driver, 0, INPUT), ('Output', driven, distance, teeth)):
        pose = poses[name + ' sprocket:1']
        phase = angle + steps * math.tau / z
        assert math.dist(pose[3][:3], [x * pitch, 0, 0]) < .001
        assert math.dist(pose[0][:2], [math.cos(phase), math.sin(phase)]) < 1e-7
    for i, name, z in link_placements(count, duplex):
        pose = poses[name]
        row = {'RowPitch/2': 1, '-RowPitch/2': -1, 0: 0}[z]
        assert abs(pose[3][2] - row * .825 * pitch / 2) < .001
        pin = complex(*pose[3][:2])
        next_pin = pin + pitch * complex(*pose[0][:2])
        assert abs(pin - pins[(i+steps)%count] * pitch) < .001
        assert abs(next_pin - pins[(i+steps+1)%count] * pitch) < .001


def verify(model, pitch, teeth, count, edited, duplex):
    delta = int(edited)
    args = ['--in', model]
    ib, ob = BORES[pitch]
    if edited:
        args.extend(['--param', f'Pitch={pitch+.5} mm', '--param', f'InputBore={ib+1} mm',
                     '--param', f'OutputBore={ob+1} mm'])
    pitch += .5 * delta
    report = json.loads(subprocess.check_output([CLI, 'eval', *args]))
    assert not any(f['error'] or f['warning'] for f in report['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in report['sketches'])
    assert report['body_count'] == count+2+(count//2 if duplex else 0)
    assert all(b['closed'] and b['volume_mm3'] > 0 and b['material'] == 'Steel' for b in report['bodies'])
    check = Part()
    check.add('component.list')
    check.add('inspect.interference')
    for label in ('Input', 'Output'):
        check.add('model.faces', body=label + ' sprocket')
    for label in ('Inner', 'Outer'):
        check.add('model.faces', body=label + ' link')
    tree, fit, first, second, *links = run(check.steps, *args)
    assert fit['checked'] == report['body_count']
    # The rounded plate ends must remain centered on the pins even after
    # a large pitch change. A valid solid alone does not guarantee that.
    for link in links:
        centers = {(round(c['origin'][0], 5), round(c['origin'][1], 5))
                   for face in link['faces'] if (c := face.get('cylinder'))
                   and abs(c['radius'] - .4*pitch) < .001}
        assert len(centers) == 2 and abs(math.dist(*centers) - pitch) < .001, centers
    verify_pose(tree, pitch, teeth, count, duplex)
    distance = layout(teeth, count)[0]
    for result, axis, bore, n in [(first, 0, ib, INPUT), (second, distance*pitch, ob, teeth)]:
        cylinders = [f['cylinder'] for f in result['faces'] if 'cylinder' in f]
        assert any(abs(c['radius']*2 - bore - delta) < .001
                   and math.dist([axis, 0], c['origin'][:2]) < .001 for c in cylinders)
        seats = {(round(c['origin'][0], 5), round(c['origin'][1], 5)) for c in cylinders
                 if abs(c['radius'] - .45*pitch) < .001}
        assert len(seats) == n


def mm(value):
    return f"{value:.4f}".rstrip('0').rstrip('.') + ' mm'


def generate(slug):
    duplex = FAMILIES[slug]
    folder = ROOT / 'chain-drives' / slug
    meta = folder / 'item.yml'
    rows = [meta.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for pitch, (ib, ob) in BORES.items():
        for teeth, (a, b) in WRAPS.items():
            for count in (36, 40):
                distance = layout(teeth, count)[0]
                key = f'p{pitch:g}-z{INPUT}-z{teeth}-l{count}'.replace('.', '-')
                dest = folder/('model.sc' if len(rows) == 2 else f'variants/{key}.sc')
                with tempfile.TemporaryDirectory() as tmp:
                    title = 'Duplex chain' if duplex else 'Roller chain'
                    raw, model = Path(tmp)/f'{title} {key}.sc', Path(tmp)/'compact.sc'
                    run(build(pitch, teeth, count, duplex).steps, '--save', raw)
                    compact_model(raw, model)
                    for edited in (False, True):
                        verify(model, pitch, teeth, count, edited, duplex)
                    dest.parent.mkdir(exist_ok=True)
                    shutil.copyfile(model, dest)
                print('Checked', key, flush=True)
                rows.extend([
                    f'  - id: {key}',
                    '    options:',
                    f'      Pitch: {mm(pitch)}',
                    f'      Ratio: "{teeth/INPUT:g}:1"',
                    f'      Links: "{count}"',
                    '    specs:',
                    f'      Input teeth: {INPUT}',
                    f'      Output teeth: {teeth}',
                    f'      Center distance: {mm(distance * pitch)}',
                    f'      Input pitch diameter: {mm(2 * radius(INPUT) * pitch)}',
                    f'      Output pitch diameter: {mm(2 * radius(teeth) * pitch)}',
                    f'      Chain length: {mm(count * pitch)}',
                    f'      Roller diameter: {mm(.6 * pitch)}',
                    f'      Inside width: {mm(.5 * pitch)}',
                    f'      Input wrap links: {a}',
                    f'      Output wrap links: {b}',
                    '      Output rotation: Same as input',
                    '      Material: Steel',
                    '    seat:',
                    f'      Input bore: {mm(ib)}',
                    f'      Output bore: {mm(ob)}',
                    f'      Sprocket width: {mm(.42 * pitch)}',
                    f'      Hub width: {mm((1.765 if duplex else .94) * pitch)}',
                ])
                if duplex:
                    rows.append(f'      Row pitch: {mm(.825 * pitch)}')
    meta.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    args = parser.parse_args()
    for item in [args.item] if args.item else FAMILIES:
        generate(item)

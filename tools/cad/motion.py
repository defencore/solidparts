"""Build and check native, editable motion components with the SolidCraft CLI."""
from pathlib import Path
import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2] / 'catalog' / 'motion'
CLI = os.environ.get('SOLIDCRAFT_CLI') or shutil.which('solidcraft-cli') or '/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli'
BRONZE, STEEL, CHROME, BLACK = '#c99049', '#a8afb9', '#dadee3', '#3d4249'


class Part:
    def __init__(self, **parameters):
        self.steps = []
        for key, value in parameters.items():
            self.add('parameters.add', name=key, expression=str(value), favorite=True)

    def add(self, command, **params):
        self.steps.append(dict(command=command, params=params))

    def cylinder(self, name, diameter, height, z=0, op='new', **extra):
        self.add('solid.cylinder', name=name, diameter=diameter, height=height,
                 base=[0, 0, z], operation=op, **extra)

    def bore(self, depth, diameter='Bore', **extra):
        self.cylinder('Through bore', diameter, f'{depth} + 2 mm', -1, 'cut', **extra)

    def chamfer(self, name, rims, distance='EdgeBreak'):
        self.add('solid.chamfer', name=name, edges=[[0, d/2, z] for d, z in rims], distance=distance)

    def finish(self, body, color, roughness=.32, material='Steel'):
        if color == BRONZE:
            material = 'Bearing bronze'
            self.add('material.create', name=material, density_g_cm3=8.8, color=color)
        bodies = body if isinstance(body, list) else [body]
        self.add('material.assign', bodies=bodies, material=material)
        self.add('appearance.assign', bodies=bodies, color=color,
                 pbr=dict(metallic=.94, roughness=roughness, dielectric_ior=1.5))


def bushing(bore, od, length, flange, thickness):
    p = Part(Bore=bore, SleeveOD=od, Length=length, FlangeOD=flange, FlangeHeight=thickness,
             OilPort=2, EdgeBreak=.4)
    p.cylinder('Sleeve blank', 'SleeveOD', 'Length - FlangeHeight', body_name='Bronze sleeve')
    p.cylinder('Thrust flange', 'FlangeOD', 'FlangeHeight', 'Length - FlangeHeight', 'join')
    p.bore('Length')
    p.chamfer('Bore lead-ins and rim breaks',
              [(bore, 0), (bore, length), (od, 0), (flange, length), (flange, length-thickness)])
    p.add('solid.torus', name='Oil distribution channel', operation='cut', major='Bore / 2',
          minor='OilPort * 0.35', center=[0, 0, 'Length/2'])
    p.add('solid.cylinder', name='Radial oil port', operation='cut', diameter='OilPort',
          base=[0, 0, 'Length/2'], axis='X', height='SleeveOD/2 + 1 mm')
    p.finish('Bronze sleeve', BRONZE)
    return p


def bearing(bore, od, width, balls):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, BallDiameter='(OuterDiameter - Bore) * 0.28',
             Pitch='(OuterDiameter + Bore) / 2', InnerRace='Pitch - BallDiameter * 0.64',
             OuterRace='Pitch + BallDiameter * 0.64', EdgeBreak='Width * 0.04')
    pitch = (od + bore)/2
    ball = (od-bore)*.28
    p.cylinder('Inner race blank', 'InnerRace', 'Width', body_name='Inner race')
    p.bore('Width')
    p.chamfer('Shaft lead-ins', [(d, z) for d in (bore, pitch-ball*.64) for z in (0, width)])
    p.cylinder('Outer race blank', 'OuterDiameter', 'Width', body_name='Outer race')
    p.bore('Width', 'OuterRace', targets=['Outer race'])
    p.chamfer('Housing lead-ins', [(d, z) for d in (od, pitch+ball*.64) for z in (0, width)])
    p.add('solid.torus', name='Groove both races', operation='cut', major='Pitch / 2',
          minor='BallDiameter * 0.51', center=[0, 0, 'Width / 2'])
    p.finish(['Inner race', 'Outer race'], STEEL)
    p.cylinder('Retainer blank', 'Pitch + BallDiameter * 0.47', 'BallDiameter * 0.72',
               'Width / 2 - BallDiameter * 0.64', body_name='Bronze cage')
    p.bore('Width', 'Pitch - BallDiameter * 0.47', targets=['Bronze cage'])
    p.chamfer('Retainer deburr', [(pitch+i*ball*.47, width/2+j*ball)
                                 for i in (-1, 1) for j in (-.64, .08)], 'BallDiameter * 0.04')
    center = ['Pitch / 2', 0, 'Width / 2']
    p.add('solid.sphere', name='Ball pocket', operation='cut', center=center,
          diameter='BallDiameter * 1.045', targets=['Bronze cage'])
    p.add('solid.pattern.circular', name='Pocket array', features=['Ball pocket'], axis='Z', count=balls)
    p.finish('Bronze cage', BRONZE)
    p.add('solid.sphere', name='Rolling element', operation='new', center=center,
          diameter='BallDiameter', body_name='Ball 1')
    p.add('solid.pattern.circular', name='Rolling elements', bodies=['Ball 1'], axis='Z',
          count=balls, body_name_template='Ball {i}', body_name_start=2)
    p.finish([f'Ball {i}' for i in range(1, balls+1)], CHROME, .14)
    return p


def spur_blank(p, name, body, teeth, module, width, backlash=.04):
    # Scale the native involute with Module before cutting the independent shaft seat.
    p.add('gear.insert', name=name, module=module, teeth=teeth, pressure_angle=20,
          face_width=width, flank_points=10, backlash=backlash)
    p.add('component.activate', component=name)
    p.add('sketch.constraint.fix', sketch='Sketch1', fixed=True,
          entities=[f'p{i+1}' for i in range(teeth*22)])
    factor = f'Module / {module:g} mm'
    p.add('parameters.change', name='d1', expression=f'FaceWidth / ({factor})')
    p.add('timeline.rename', feature='Sketch1', name='Involute outline')
    p.add('timeline.rename', feature='Extrude1', name='Tooth face')
    p.add('body.rename', body='Body1', name=body)
    p.add('solid.scale', name='Scale tooth pitch', bodies=[body], factor=factor, origin=[0, 0, 0])


def gear(teeth, module, bore, width):
    p = Part(Module=module, PitchDiameter=f'Module * {teeth}', Bore=bore, HubDiameter='Bore + 8 mm',
             HubHeight=4, FaceWidth=width, KeyWidth=3, KeyDepth=1.4,
             ReliefCircle='PitchDiameter/2 + Bore/2 + 1 mm', ReliefDiameter='PitchDiameter/4 - Bore/2',
             EdgeBreak=.35)
    spur_blank(p, 'Spur gear', 'Pinion', teeth, module, width)
    p.cylinder('Raised boss', 'HubDiameter', 'HubHeight', 'FaceWidth', 'join')
    p.bore('FaceWidth + HubHeight')
    p.chamfer('Bore and hub lead-ins', [(bore, 0), (bore, width+4), (bore+8, width+4)])
    p.add('solid.box', name='Parallel keyseat', operation='cut', length='Bore/2 + KeyDepth', width='KeyWidth',
          height='FaceWidth + HubHeight + 2 mm', corner=[0, '-KeyWidth/2', -1])
    p.add('solid.cylinder', name='Lightening hole', operation='cut', diameter='ReliefDiameter',
          height='FaceWidth + 2 mm', base=['ReliefCircle / 2', 0, -1])
    p.add('solid.pattern.circular', name='Lightening holes', features=['Lightening hole'], axis='Z', count=6)
    p.finish('Pinion', STEEL)
    p.add('component.activate', component='root')
    return p


def radial_tap(p, name, radius, z, thread='M4', axis=0):
    position = [0, 0, z]
    direction = [0, 0, 0]
    position[axis] = f'{radius} + 1 mm'
    direction[axis] = -1
    p.add('solid.hole', name=name, position=position, direction=direction, depth=radius,
          thread=thread, thread_class='6H', modeled=True)


def pulley(teeth, bore, belt_width):
    p = Part(Bore=bore, Pitch=3, BeltWidth=belt_width, Track='BeltWidth + 1 mm', FlangeHeight=1,
             DrumOD=f'Pitch * {teeth / math.pi:.10f} - 0.72 mm', FlangeOD='DrumOD + 3 mm',
             HubDiameter=14, HubHeight=7, Height='Track + FlangeHeight * 2 + HubHeight',
             GrooveRadius=.9, EdgeBreak=.28)
    track = belt_width + 1
    flange = teeth * 3 / math.pi - .72 + 3
    p.cylinder('Tooth blank', 'DrumOD', 'Track', 'FlangeHeight', body_name='Pulley')
    p.add('solid.cylinder', name='Round belt pocket', operation='cut', radius='GrooveRadius',
          base=['DrumOD/2', 0, 0], height='Track + 2 * FlangeHeight')
    p.add('solid.pattern.circular', name='Belt pockets', features=['Round belt pocket'], axis='Z', count=teeth)
    p.cylinder('Lower guide', 'FlangeOD', 'FlangeHeight', 0, 'join')
    p.cylinder('Upper guide', 'FlangeOD', 'FlangeHeight', 'FlangeHeight + Track', 'join')
    p.cylinder('Mounting boss', 'HubDiameter', 'HubHeight', 'Height - HubHeight', 'join')
    p.bore('Height')
    p.chamfer('Guide and bore lead-ins', [(flange, z) for z in [0, 1, track+1, track+2]]
              + [(bore, 0), (bore, track+9), (14, track+9)])
    radial_tap(p, 'Radial locking screw', 'HubDiameter / 2', 'Height - HubHeight / 2', 'M3')
    p.finish('Pulley', '#ccd1db', material='Aluminum')
    return p


def coupling(bore, od, length):
    p = Part(Bore=bore, Outside=od, Length=length, StopDiameter='Bore - 2 mm', StopWidth=2,
             SeatDepth='(Length - StopWidth) / 2', EndOffset='Length / 4', EdgeBreak=.55)
    p.cylinder('Turned sleeve', 'Outside', 'Length', body_name='Coupling')
    p.bore('Length', 'StopDiameter')
    p.cylinder('Input seat', 'Bore', 'SeatDepth + 1 mm', -1, 'cut')
    p.cylinder('Output seat', 'Bore', 'SeatDepth + 1 mm', 'Length - SeatDepth', 'cut')
    p.chamfer('Shaft entry and edge breaks', [(d, z) for d in (bore, od) for z in (0, length)])
    for i, z in enumerate(('Length / 2 - StopWidth / 2', 'Length / 2 + StopWidth / 2'), 1):
        p.add('solid.torus', operation='cut', major='Outside / 2', minor='.35 mm',
              name=f'Stop witness groove {i}', center=[0, 0, z])
    for label, z in [('Input', 'EndOffset'), ('Output', 'Length - EndOffset')]:
        for direction in (0, 1):
            radial_tap(p, f'{label} tap {direction+1}', 'Outside / 2', z, 'M4', direction)
    p.finish('Coupling', '#8e9aa6', material='Aluminum')
    return p


def collar(bore, od, width):
    p = Part(Bore=bore, Outside=od, Width=width, Slit=1.5, EdgeBreak=.45,
             BoltOffset='(Bore + Outside) / 4 - 0.5 mm', SeatLand=4.8,
             HeadDiameter=7.8, Clearance=4.5)
    p.cylinder('Collar blank', 'Outside', 'Width', body_name='Clamp collar')
    p.bore('Width')
    p.chamfer('Bore and rim lead-ins', [(d, z) for d in (bore, od) for z in (0, width)])
    p.add('solid.box', operation='cut', name='Clamp slit', length='Outside/2 + 1 mm', width='Slit',
          height='Width + 2 mm', corner=[0, '-Slit/2', -1])
    p.add('solid.cylinder', operation='cut', name='M4 clearance', diameter='Clearance',
          axis='Y', height='Outside / 2', base=['BoltOffset', 0, 'Width/2'])
    p.add('solid.cylinder', operation='cut', name='Socket cap counterbore', diameter='HeadDiameter',
          axis='Y', height='Outside / 2', base=['BoltOffset', 'SeatLand', 'Width/2'])
    p.add('solid.hole', name='M4 clamp thread', position=['BoltOffset', '-Slit/2', 'Width/2'],
          direction=[0, -1, 0], thread='M4', modeled=True, thread_class='6H')
    p.finish('Clamp collar', BLACK)
    return p


def spur_sizes():
    for module in (2, 1.5):
        for bore in (10, 8):
            for width in (10, 8):
                for teeth in (20, 24, 28, 32):
                    # Preserve existing links to the four original sizes.
                    key = f'z{teeth}'
                    if (module, bore, width) != (2, 10, 10):
                        key = f'm{module:g}-{key}-d{bore}-w{width}'.replace('.', 'p')
                    yield key, (teeth, module, bore, width)


def write_spur_sizes(path):
    lines = [path.read_text().split('\nvariants:\n')[0], 'variants:']
    for key, (teeth, module, bore, width) in spur_sizes():
        lines.extend([
            f'  - id: {key}',
            f'    options: {{Module: {module:g} mm, Teeth: "{teeth}", Bore: {bore} mm, Face width: {width} mm}}',
            '    specs:',
            f'      Pitch diameter: {module*teeth:g} mm',
            f'      Tip diameter: {module*(teeth+2):g} mm',
            '      Pressure angle: 20°',
            f'      Hub diameter: {bore+8} mm',
            f'      Overall height: {width+4} mm',
            '      Material: Steel',
            '    seat:',
            f'      Shaft diameter: {bore} mm',
            '      Keyseat width: 3 mm',
            '      Keyseat depth: 1.4 mm',
            '      Keyseat direction: +X',
        ])
    path.write_text('\n'.join(lines) + '\n')


# Variant IDs correspond to the item.yml entries. The first is model.sc.
PARTS = {
    'bearings/ball-bearing': (bearing, 'Width', {
        '608': (8, 22, 7, 7), '6000': (10, 26, 8, 8), '6001': (12, 28, 8, 8), '6002': (15, 32, 9, 9)}),
    'bearings/flanged-bushing': (bushing, 'Length', {
        'd12': (12, 16, 20, 22, 2), 'd8': (8, 12, 12, 18, 2),
        'd10': (10, 14, 16, 20, 2), 'd15': (15, 20, 25, 26, 3)}),
    'gears/spur-gear': (gear, 'FaceWidth', dict(spur_sizes())),
    'belt-drives/timing-pulley': (pulley, 'BeltWidth', {
        'z20-d5': (20, 5, 9), 'z20-d8': (20, 8, 9), 'z24-d5': (24, 5, 9), 'z24-d8': (24, 8, 9)}),
    'shaft-hardware/shaft-collar': (collar, 'Width', {
        'd10': (10, 30, 12), 'd8': (8, 28, 12), 'd12': (12, 32, 12), 'd16': (16, 36, 12)}),
    'shaft-hardware/rigid-coupling': (coupling, 'Length', {
        'd8': (8, 20, 30), 'd6': (6, 18, 25), 'd10': (10, 22, 32)}),
}


def targets(build, values):
    """Return expected assembled size, axial edit target, bore, body count and bore owner."""
    if build is gear:
        teeth, module, bore, width = values
        return module*(teeth+2), width+4, width, bore, 1, 'Pinion'
    if build is pulley:
        teeth, bore, width = values
        return 3*teeth/math.pi + 2.28, width+10, width, bore, 1, 'Pulley'
    bore, od, length = values[:3]
    if build is bearing:
        return od, length, length, bore, values[3]+3, 'Inner race'
    if build is bushing:
        return values[3], length, length, bore, 1, 'Bronze sleeve'
    return od, length, length, bore, 1, 'Clamp collar' if build is collar else 'Coupling'


def validate_size(measure, diameter, height, count):
    assert measure['body_count'] == count, measure['body_count']
    assert not measure.get('unmeasured_bodies')
    bodies = measure['bodies']
    assert all(b['closed'] and b['volume_mm3'] > 0 and b['material'] != 'Default' for b in bodies)
    for axis, expected in enumerate((diameter, diameter, height)):
        span = max(b['bbox']['max'][axis] for b in bodies) - min(b['bbox']['min'][axis] for b in bodies)
        # A slit and involute tooth tips can stop just short of the circular envelope.
        assert abs(span - expected) < (.04 if axis < 2 else .001), (axis, span, expected)


def run(commands, *args):
    output = subprocess.check_output([CLI, 'run', '-', '--results', '--param-check', 'strict', *args],
                                     text=True, input=json.dumps({'commands': commands}))
    results = json.loads(output)
    for step, delta in zip(commands, results, strict=True):
        if step['command'].startswith('solid.'):
            assert not delta.get('warning') and not delta.get('removed_bodies'), delta
            assert delta.get('created_bodies') or delta.get('changed_bodies'), delta
        elif step['command'] == 'inspect.interference':
            assert not any(delta[k] for k in ('count', 'unchecked', 'pairs_not_checked',
                                              'budget_exceeded', 'truncated')), delta
    return results


def compact_model(source, destination):
    with zipfile.ZipFile(source) as model, zipfile.ZipFile(destination, 'w') as archive:
        for entry in model.infolist():
            if not entry.filename.startswith('cache/'):
                archive.writestr(entry, model.read(entry), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def seat_tool(build, values, path, title):
    """Make a separate nominal housing cutter at the bearing's own origin."""
    _, od, length, *extra = values
    parameters = dict(SeatDiameter=od, SeatDepth=length, DiameterAllowance=0)
    if build is bushing:
        parameters.update(FlangeDiameter=extra[0], RecessDepth=extra[1])
    p = Part(**parameters)
    body = 'CUT TOOL - Housing seat'
    depth = 'SeatDepth - RecessDepth' if build is bushing else 'SeatDepth'
    p.cylinder('Housing pocket', 'SeatDiameter + DiameterAllowance', depth, body_name=body)
    if build is bushing:
        p.cylinder('Flush flange pocket', 'FlangeDiameter', 'RecessDepth', depth, 'join')
    p.add('appearance.assign', bodies=[body], color='#0aa5c9', opacity=.35)
    p.add('inspect.measure')
    p.add('model.faces', body=body)
    with tempfile.TemporaryDirectory() as temp:
        raw, compact = Path(temp)/f'{title} seat.sc', Path(temp)/'compact.sc'
        report, faces = run(p.steps, '--save', raw)[-2:]
        diameters = {round(f['cylinder']['radius']*2, 5) for f in faces['faces'] if 'cylinder' in f}
        assert diameters == ({od, extra[0]} if build is bushing else {od})
        compact_model(raw, compact)
        edited = json.loads(subprocess.check_output([CLI, 'eval', compact, '--param', f'SeatDepth={length+1} mm']))
        for delta, result in enumerate((report, edited)):
            tool, = result['bodies']
            radius = max(diameters)/2
            bbox = tool['bbox']['min'] + tool['bbox']['max']
            target = [-radius, -radius, 0, radius, radius, length+delta]
            assert tool['closed'] and all(abs(x-y) < .001 for x, y in zip(bbox, target, strict=True))
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(compact, path)
        print(f'Checked {path.relative_to(ROOT)}', flush=True)


def generate(build, param, values, path, title):
    diameter, height, editable, bore, count, owner = targets(build, values)
    p = build(*values)
    p.add('inspect.interference')
    p.add('inspect.measure')
    p.add('model.faces', body=owner)
    with tempfile.TemporaryDirectory() as temp:
        raw, compact = Path(temp)/f'{title}.sc', Path(temp)/'compact.sc'
        measure, faces = run(p.steps, '--save', raw)[-2:]
        validate_size(measure, diameter, height, count)
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        assert any(abs(2 * c['radius'] - bore) < .001 and math.hypot(*c['origin'][:2]) < .001
                   and abs(c['axis'][2]) > .999 for c in cylinders), owner
        if build is gear:
            windows = {(round(c['origin'][0], 4), round(c['origin'][1], 4)) for c in cylinders
                       if math.hypot(*c['origin'][:2]) > .1}
            assert len(windows) == 6, windows
        if build is collar:
            assert all(any(abs(2*c['radius']-d) < .001 and abs(c['axis'][1]) > .999
                           for c in cylinders) for d in (7.8, 4.5))
        compact_model(raw, compact)
        # Check the native design after a parameter change without a cached solid.
        report = json.loads(subprocess.check_output([CLI, 'eval', compact, '--param', f'{param}={editable+1} mm']))
        assert not any(f['error'] or f['warning'] for f in report['timeline']), report['timeline']
        assert all(s['dof'] == 0 for s in report['sketches'])
        validate_size(report, diameter, height+1, count)
        if build is gear:
            teeth, module = values[:2]
            edited = json.loads(subprocess.check_output(
                [CLI, 'eval', compact, '--param', f'Module={module+.1:g} mm']))
            validate_size(edited, (module+.1)*(teeth+2), height, count)
        if count > 1:
            run([{'command': 'inspect.interference'}], '--in', compact, '--param', f'{param}={editable+1} mm')
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(compact, path)
        print(f'Checked {path.relative_to(ROOT)}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=[Path(key).name for key in PARTS])
    opts = parser.parse_args()
    for key, (build, param, variants) in PARTS.items():
        if not opts.item or Path(key).name == opts.item:
            for i, (variant, dimensions) in enumerate(variants.items()):
                filename = 'model.sc' if i == 0 else f'variants/{variant}.sc'
                title = Path(key).name.replace('-', ' ').capitalize() + ' ' + variant.upper()
                generate(build, param, dimensions, ROOT / key / filename, title)
                if build in (bearing, bushing):
                    seat_tool(build, dimensions, ROOT / key / 'seats' / f'{variant}.sc', title)
            if build is gear:
                write_spur_sizes(ROOT / key / 'item.yml')

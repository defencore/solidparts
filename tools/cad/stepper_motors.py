"""Editable NEMA stepper envelopes. Run stepper_motors.py [11 14 17 23]."""
import math
import sys

from component import build
from configure_pairs import read
from enclosure_parts import box, drill
from hardware import mm
from motion import Part, ROOT, CHROME, run
from special_bearings import polymer

GROUP = 'cnc/steppers'
# Face width, mounting pitch, pilot OD and height, tap and usable depth.
# Size 23 takes screws through a flange, with open space behind the ears.
FRAMES = {
    11: (28.2, 23, 22, 2, 'M2.5', 2.5),
    14: (35.2, 26, 22, 2, 'M3', 4),
    17: (42.3, 31, 22, 2, 'M3', 4.5),
    23: (57.3, 47.14, 38.1, 1.6, None, 4.8),
}
# Body length, shaft diameter, projection from the mounting face, D-flat length.
SHAFTS = {
    11: [(45, 5, 20, 15), (51, 5, 20, 15)],
    14: [(34, 5, 24, 15), (28, 5, 24, 15), (42, 5, 24, 15), (52, 5, 24, 15)],
    17: [(40, 5, 24, 15), (21.5, 5, 20, 16.5), (39, 5, 22, 15), (48, 5, 24, 15),
         (60, 5, 24, 15)],
    23: [(82, 8, 21, 15), (52, 6.35, 21, 15), (76.5, 6.35, 21, 15),
         (76.5, 6, 21, 15), (113, 10, 24, 20)],
}


def configurations(frame):
    side, pitch, pilot, height, tap, depth = FRAMES[frame]
    mounting = dict(TapDepth=depth) if tap else dict(FlangeDepth=depth, HoleDiameter=5.2)
    for length, shaft, reach, flat in SHAFTS[frame]:
        yield dict(FrameWidth=side, BodyLength=length, HolePitch=pitch,
                   PilotDiameter=pilot, PilotHeight=height, **mounting,
                   ShaftDiameter=shaft, ShaftLength=reach, FlatLength=flat,
                   FlatDepth=.5, ShaftAngle=0)


def octagon(p, body, clip, base, height):
    a, b = 'FrameWidth/2', f'(FrameWidth/2 - {clip})'
    p.add('sketch.create', name=body+' outline', plane='XY', offset=base)
    p.add('sketch.line', closed=True, infer=False, points=[
        [b, a], ['-'+b, a], ['-'+a, b], ['-'+a, '-'+b],
        ['-'+b, '-'+a], [b, '-'+a], [a, '-'+b], [a, b]])
    p.add('sketch.finish')
    p.add('solid.extrude', name=body, distance=height, body_name=body)


def terminals(p):
    # A recessed four-pole connector keeps the plug inside the nominal envelope.
    x, y, z = '-FrameWidth * 0.15', 'FrameWidth/2', '-BodyLength + RearDepth/2'
    box(p, 'Rear cover', [x, y+' - 4 mm', z+' - 2 mm'], 'FrameWidth*0.3', 5, 4,
        'Terminal pocket', 'cut')
    box(p, 'Socket', [x, y+' - 4 mm', z+' - 2 mm'], 'FrameWidth*0.3', 4, 4)
    box(p, 'Socket', [x+' + 0.6 mm', y+' - 3.3 mm', z+' - 1.4 mm'],
        'FrameWidth*0.3 - 1.2 mm', 4, 2.8, 'Plug recess', 'cut')
    polymer(p, ['Socket'], 'Connector nylon', '#e1dfd7', 1.15)
    for i, name in enumerate(('A1', 'A2', 'B1', 'B2')):
        box(p, name, [f'FrameWidth * {(i-1.5)*.06:g} - 0.2 mm', y+' - 3.3 mm', z+' - 0.2 mm'],
            .4, 2.8, .4)
        p.finish(name, '#d9ae55', material='Brass')


def motor(d, tap):
    p = Part()
    for key, value in d.items():
        p.add('parameters.add', name=key, unit='deg' if key == 'ShaftAngle' else 'mm', expression=str(value))
    for key, expr in dict(
            FrontDepth='TapDepth + 2 mm' if tap else 'FlangeDepth',
            RearDepth='min(BodyLength / 3, FrameWidth * 0.24)',
            Stack='BodyLength - FrontDepth - RearDepth',
            BearingOD='PilotDiameter * 0.64', RotorOD='FrameWidth * 0.51',
            Corner='FrameWidth * 0.12' if tap else 'FrameWidth * 0.32').items():
        p.add('parameters.add', name=key, expression=expr)

    # Face at Z=0. Pilot and output shaft project toward positive Z.
    octagon(p, 'Front cover', 'FrameWidth * 0.065', '-FrontDepth', 'FrontDepth')
    p.cylinder('Mounting pilot', 'PilotDiameter', 'PilotHeight', 0, 'join')
    drill(p, 'Front cover', [0, 0, '-FrontDepth - 1 mm'], 'BearingOD',
          'FrontDepth + PilotHeight + 2 mm', 'Front bearing seat')
    for i, (x, y) in enumerate((('-', '-'), ('', '-'), ('', ''), ('-', '')), 1):
        pos = [x+'HolePitch/2', y+'HolePitch/2', 0]
        if tap:
            p.add('solid.hole', name=f'Face tap {i}', position=pos, direction=[0, 0, -1],
                  depth='TapDepth', thread=tap, thread_class='6H', modeled=False)
        else:
            drill(p, 'Front cover', [*pos[:2], '-FrontDepth - 1 mm'], 'HoleDiameter',
                  'FrontDepth + 2 mm', f'Flange clearance {i}')
    p.finish('Front cover', '#b9bec5', material='Aluminum')

    octagon(p, 'Stator', 'Corner', '-BodyLength + RearDepth', 'Stack')
    drill(p, 'Stator', [0, 0, '-BodyLength'], 'RotorOD + 0.4 mm', 'BodyLength', 'Rotor clearance')
    p.finish('Stator', '#343a41', roughness=.48)
    octagon(p, 'Rear cover', 'FrameWidth * 0.065' if tap else 'Corner', '-BodyLength', 'RearDepth')
    drill(p, 'Rear cover', [0, 0, '-BodyLength - 1 mm'], 'BearingOD', 'RearDepth + 2 mm',
          'Rear bearing seat')
    terminals(p)
    p.finish('Rear cover', '#aab2bd', material='Aluminum')
    for side, base, width in [('Front', '-FrontDepth', 'FrontDepth + PilotHeight - 0.5 mm'),
                              ('Rear', '-BodyLength + 0.5 mm', 'RearDepth - 0.5 mm')]:
        body = side+' bearing'
        p.cylinder(body, 'BearingOD', width, base, body_name=body)
        drill(p, body, [0, 0, base+' - 1 mm'], 'ShaftDiameter + 0.1 mm', width+' + 2 mm',
              side+' journal bore')
        p.finish(body, '#525967')

    p.add('component.create', name='Spindle', grounded=False)
    p.cylinder('Motor shaft', 'ShaftDiameter', 'BodyLength + ShaftLength - 1 mm',
               '-BodyLength + 1 mm', body_name='Rotor')
    p.cylinder('Rotor stack', 'RotorOD', 'Stack - 1 mm', '-BodyLength + RearDepth + 0.5 mm',
               'join', targets=['Rotor'])
    box(p, 'Rotor', ['ShaftDiameter/2 - FlatDepth', '-ShaftDiameter', 'ShaftLength - FlatLength'],
        'ShaftDiameter', 'ShaftDiameter*2', 'FlatLength + 1 mm', 'D flat', 'cut')
    p.finish('Rotor', CHROME)
    p.add('component.activate', component='root')
    axis = dict(point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])
    p.add('joint.create', name='Rotation', type='revolute', flip=True, values=['ShaftAngle'],
          a=dict(occurrence='root', **axis), b=dict(occurrence='Spindle:1', **axis))
    p.add('motion.study', name='One shaft turn', steps=72,
          keys=[dict(joint='Rotation', points=[[0, 0], [72, 360]])])
    return p


def verify(path, dims, tap):
    p = Part()
    p.add('motion.trace', occurrence='Spindle:1', point=[1, 0, 0], study='One shaft turn', samples=5)
    p.add('joint.list')
    p.add('inspect.interference')
    p.add('model.faces', body='Front cover')
    p.add('model.faces', body='Rotor')
    # Exercise a single full motor step and an arbitrary pose with a longer stack.
    p.add('parameters.change', changes={'ShaftAngle': '1.8 deg'})
    p.add('component.list')
    p.add('inspect.interference')
    p.add('parameters.change', changes={'BodyLength': mm(dims['BodyLength'] + 3),
                                        'ShaftLength': mm(dims['ShaftLength'] + 2),
                                        'ShaftDiameter': mm(dims['ShaftDiameter'] + .5),
                                        'ShaftAngle': '-65 deg'})
    p.add('component.list')
    p.add('inspect.measure')
    p.add('inspect.interference')
    trace, joints, _, face, rotor, step, one, _, edit, turned, sizes, _ = run(p.steps, '--in', path)
    assert not any(joints[k] for k in ('errors', 'conflicts', 'floating')), path
    assert not step['errors'] and not edit['errors'], path
    assert trace['stopped_at'] is None and len(trace['points']) == 5, path
    for i, point in enumerate(trace['points']):
        t = i*math.pi/2
        assert math.dist(point, [math.cos(t), math.sin(t), 0]) < .001, path
    for assembly, angle in [(one, 1.8), (turned, -65)]:
        mat = assembly['components'][0]['children'][0]['transform']
        t = math.radians(angle)
        assert math.dist(mat[0][:2], [math.cos(t), math.sin(t)]) < 1e-7, path
        assert math.dist(mat[3][:3], [0, 0, 0]) < .001, path
    assert sizes['body_count'] == 11 and all(b['closed'] for b in sizes['bodies']), path
    bounds = {b['name']: b['bbox'] for b in sizes['bodies']}
    assert abs(bounds['Rear cover']['min'][2] + dims['BodyLength'] + 3) < .001, path
    assert abs(bounds['Rotor']['max'][2] - dims['ShaftLength'] - 2) < .001, path

    # Measure the actual pilot, four holes and flat plane, not only the inputs.
    def check_cylinder(x, y, diameter, depth):
        target = [x, y, diameter, depth]
        for f in face['faces']:
            if c := f.get('cylinder'):
                length = f['area']/(math.tau*c['radius'])
                actual = [*c['origin'][:2], 2*c['radius'], length]
                if math.dist(actual, target) < .001:
                    return
        raise AssertionError((path, target))

    check_cylinder(0, 0, dims['PilotDiameter'], dims['PilotHeight'])
    half = dims['HolePitch']/2
    # Cosmetic M2.5 and M3 taps leave their pilot drills in the solid.
    bore = {'M2.5': 2.05, 'M3': 2.5}[tap] if tap else dims['HoleDiameter']
    for x in (-half, half):
        for y in (-half, half):
            check_cylinder(x, y, bore, dims.get('TapDepth') or dims['FlangeDepth'])
    flat = [dims['ShaftDiameter']/2 - dims['FlatDepth'], 0, dims['ShaftLength'] - dims['FlatLength']/2]
    assert any(math.dist(f['centroid'], flat) < .001 for f in rotor['faces']), path


def generate(frame):
    slug = f'nema{frame}-stepper'
    label = f'NEMA {frame}'
    _, _, _, _, tap, depth = FRAMES[frame]
    fixing = f'4 × {tap}' if tap else '4 × Ø5.2 mm'
    seats = {'Hole pitch': 'HolePitch', 'Pilot diameter': 'PilotDiameter', 'Pilot height': 'PilotHeight',
             'Mounting holes': fixing, 'Tap depth' if tap else 'Flange thickness': mm(depth),
             'Shaft projection': 'ShaftLength', 'Flat length': 'FlatLength', 'Flat depth': 'FlatDepth'}
    guide = (f'Four blind {tap} holes have {depth:g} mm thread depth. The taps use cosmetic threads.'
             if tap else 'Four Ø5.2 mm holes pass through the front flange for M5 screws.')
    rows = list(configurations(frame))
    build(GROUP, slug, label+' stepper motor', lambda d: motor(d, tap), rows, standard=label,
          source='Assembly', family='stepper', bodies=11, units={'ShaftAngle': 'deg'},
          options={'Motor': label, 'Body length': 'BodyLength', 'Shaft diameter': 'ShaftDiameter'},
          specs={'Frame width': 'FrameWidth', 'Shaft type': 'D shaft', 'Step angle': '1.8°',
                 'Steps per turn': '200', 'Winding': 'Bipolar', 'Material': 'Aluminum / steel'},
          description='Bipolar stepper with a rotating D shaft, square mounting face and round pilot.',
          application='Check the motor mount, shaft reach and pulley or coupling clearance. ' + guide,
          principle='The mounting face is at Z = 0. ShaftLength includes the pilot height. '
                    'Play One shaft turn or set ShaftAngle to 1.8 deg for one full step. '
                    'The connector and internal parts are simplified. The layout omits wiring and windings.',
          keywords=[f'NEMA{frame}', 'bipolar stepper motor', 'CNC', '3D printer', 'step motor',
                    'кроковий двигун', 'кроковий мотор', 'крокові двигуни', 'біполярний', 'ЧПК', '3д принтер'],
          seat=seats,
          notes={'ShaftAngle': 'Rotor angle in degrees. Positive is counterclockwise from the shaft end.',
                 'ShaftLength': 'Distance from mounting face to tip, including the pilot.',
                 'FlatDepth': 'Radial cut from the round shaft. The D dimension is ShaftDiameter - FlatDepth.',
                 'FlatLength': 'Length from the shaft tip. Keep the flat clear of the pilot.',
                 'BodyLength': 'Mounting face to rear cover, excluding shaft and pilot.',
                 'HolePitch': 'Center spacing on each side of the four-hole mounting square.'})
    folder = ROOT.parent / GROUP / slug
    for path in folder.rglob('*.sc'):
        params = {p['name']: p['expr'] for p in read(path)['params']}
        dims = {key: float(params[key].split()[0]) for key in rows[0]}
        verify(path, dims, tap)
        rows.remove(dims)
    assert not rows, rows


if __name__ == '__main__':
    for n in map(int, sys.argv[1:] or FRAMES):
        generate(n)

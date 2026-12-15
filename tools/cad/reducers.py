"""Open planetary and bevel reducers for rotary_parts.py."""
import math

from cone_drives import blank, cut
from configure_pairs import read, write
from motion import ROOT, STEEL, Part, run


def seat_planets():
    """Synchronize the cached joint and occurrence positions in each preset."""
    for path in (ROOT / 'reducers' / 'inline-speed-reducer' / 'variants').glob('*.sc'):
        doc = read(path)
        params = {p['name']:p['expr'] for p in doc['params']}
        radius = 18 * float(params['Outside'].split()[0]) / 62.5
        phase = float(params['InputAngle'].split()[0]) / 4
        occurrences = {o['id']:o for o in doc['occurrences']}
        for joint in doc['assembly']['joints']:
            if joint['name'].startswith('Spin '):
                angle = math.radians(phase + (int(joint['name'].split()[1])-1)*120)
                center = [radius*math.cos(angle), radius*math.sin(angle)]
                joint['offset_xy'] = center
                occurrences[joint['b']['occurrence']]['transform'][3][:2] = center
        write(path, doc)


def verify_reducer(slug):
    """Check the exported joints and gear fit, including the cached opening pose."""
    inline = slug == 'inline-speed-reducer'
    driven = 'Carrier:1' if inline else 'Driven:1'
    ratio = .25 if inline else -.5
    for path in (ROOT / 'reducers' / slug).rglob('*.sc'):
        p = Part()
        p.add('motion.trace', occurrence=driven, point=[10, 0, 0],
              study='One input turn', samples=5)
        angles_to_check = (0, 7, 37, 83, 180, 359) if path.name == 'model.sc' else (0, 57)
        for angle in angles_to_check:
            p.add('joint.drive', joint='Input', value=angle)
            p.add('joint.list')
            p.add('inspect.interference')
        trace, *results = run(p.steps, '--in', path)
        assert len(trace['points']) == 5 and trace['stopped_at'] is None, path
        for i, point in enumerate(trace['points']):
            t = math.radians(i * 90 * ratio)
            assert math.dist(point, [10*math.cos(t), 10*math.sin(t), 0]) < .001, path
        for i, angle in enumerate(angles_to_check):
            joints, fit = results[3*i+1:3*i+3]
            assert not any(joints[k] for k in ('errors', 'conflicts', 'floating')), path
            assert fit['checked'] == (7 if inline else 3), path
            values = {j['name']:j['values'][0]['value'] for j in joints['joints']}
            assert abs(values['Output'] - angle * ratio) < .001, path


def angles(p, ratio, motion):
    p.add('parameters.add', name='InputAngle', unit='deg', expression='5 deg')
    p.add('parameters.add', name='Ratio', unit='', expression=ratio)
    p.add('parameters.add', name='OutputAngle', unit='deg', expression=motion)


def keyway(p, body, end, start):
    slot, depth = end+'KeyWidth', end+'KeyDepth'
    p.add('solid.box', name=end+' shaft keyway', targets=[body], operation='cut',
          corner=['-'+slot+'/2', end+'Diameter/2 - '+depth, start],
          length=slot, width=depth+' + 1 mm', height=end+'Length')


def carrier(p):
    p.cylinder('Carrier hub', 'OutputDiameter + 2*Module', '4*Module', 'WebStart', body_name='Carrier')
    p.cylinder('Carrier journal', 'OutputDiameter', 'Front + PilotHeight + OutputLength - WebStart',
               'WebStart', 'join', targets=['Carrier'])
    keyway(p, 'Carrier', 'Output', 'Front + PilotHeight')
    p.add('solid.box', name='Radial arm', corner=[0, '-4*Module', 'WebStart'],
          length='OrbitRadius', width='8*Module', height='4*Module', operation='join', targets=['Carrier'])
    p.add('solid.cylinder', name='Pin boss', diameter='8*Module', height='4*Module',
          base=['OrbitRadius', 0, 'WebStart'], operation='join', targets=['Carrier'])
    p.add('solid.cylinder', name='Planet pin', diameter='PlanetBore - 0.1 mm', height='WebStart',
          base=['OrbitRadius', 0, 0], operation='join', targets=['Carrier'])
    p.add('solid.pattern.circular', name='Three supports', features=['Radial arm','Pin boss','Planet pin'],
          count=3, axis='Z')
    p.add('solid.move', name='Output rotation', bodies=['Carrier'], axis=[0,0,1], angle='OutputAngle')
    p.finish('Carrier', '#c17948')


def coaxial_frame(p):
    # Front shaft support on two posts leaves the planets and carrier visible.
    p.cylinder('Motor flange', 'FlangeDiameter', 'FlangeThickness', '-Rear', body_name='Frame')
    p.add('solid.cylinder', name='Motor bolt', diameter='MountHole', height='FlangeThickness + 2 mm',
          base=['BoltCircle/sqrt(8)', 'BoltCircle/sqrt(8)', '-Rear - 1 mm'],
          operation='cut', targets=['Frame'])
    p.add('solid.pattern.circular', name='Motor pattern', axis='Z', count=4, features=['Motor bolt'])
    p.cylinder('Input register', 'InputPilot', 'PilotHeight', '-Rear - PilotHeight', 'join', targets=['Frame'])
    p.cylinder('Input support', 'InputPilot + 4*Module', 'Rear - Module', '-Rear', 'join', targets=['Frame'])
    p.cylinder('Stationary backplate', 'Outside', '3*Module', '-4*Module', 'join', targets=['Frame'])
    p.cylinder('Ring seat', 'Outside', 'Module', '-Module', 'join', targets=['Frame'])
    p.cylinder('Gear clearance', '58*Module', '2*Module', '-Module', 'cut', targets=['Frame'])
    p.cylinder('Input bearing', 'InputDiameter + 0.1 mm', 'Rear + PilotHeight + 2 mm',
               '-Rear - PilotHeight - 1 mm', 'cut', targets=['Frame'])
    for side, sign in [('Left','-'),('Right','')]:
        p.add('solid.cylinder', name=side+' post', diameter='FlangeThickness', height='Length - FlangeThickness',
              base=[0, sign+'BoltCircle/2', '-Rear + FlangeThickness'], operation='join', targets=['Frame'])
    p.add('solid.box', name='Output bridge', length='1.6*FlangeThickness', width='BoltCircle',
          height='FlangeThickness', corner=['-0.8*FlangeThickness','-BoltCircle/2','Front - FlangeThickness'],
          operation='join', targets=['Frame'])
    p.cylinder('Output register', 'OutputPilot', 'PilotHeight + FlangeThickness',
               'Front - FlangeThickness', 'join', targets=['Frame'])
    p.cylinder('Output bearing', 'OutputDiameter + 0.1 mm', 'PilotHeight + FlangeThickness + 2 mm',
               'Front - FlangeThickness - 1 mm', 'cut', targets=['Frame'])
    p.finish('Frame', '#446780', material='Aluminum')


def inline_reducer(d):
    # A fixed ring and equal 18-tooth sun and planets give a 4:1 carrier.
    p = Part(**d, Module='Outside/62.5', FaceWidth='8*Module', OrbitRadius='18*Module',
             PlanetBore='6*Module', WebStart='FaceWidth + Module', Rear='Length*0.42', Front='Length - Rear')
    angles(p, '1 + 54/18', 'InputAngle / Ratio')
    p.add('parameters.add', name='PlanetAngle', unit='deg', expression='OutputAngle * (1 - 54/18)')
    for name, teeth in [('Ring',54), ('Sun',18), ('Planet',18)]:
        p.add('gear.insert', name=name, teeth=teeth, module=1, face_width=8,
              pressure_angle=20, backlash=.04, flank_points=8,
              **(dict(internal=True, rim_thickness=3) if name == 'Ring' else {}))
    p.add('parameters.change', changes={f'd{i}':'FaceWidth / (Module / 1 mm)' for i in range(1,5)})
    for i, (name, points, color) in enumerate([
            ('Ring',54*16,'#55758e'), ('Sun',18*18,'#d9a04f'), ('Planet',18*18,STEEL)], 1):
        p.add('component.activate', component=name)
        if i == 1:
            p.add('sketch.constraint.fix', sketch='Sketch1', fixed=True, entities=['c1'])
        p.add('sketch.constraint.fix', sketch=f'Sketch{i+1}', fixed=True,
              entities=[f'p{j+1}' for j in range(points)])
        p.add('body.rename', body=f'Body{i}', name=name)
        p.add('solid.scale', name=name+' module', bodies=[name], factor='Module / 1 mm')
        if name == 'Sun':
            p.cylinder('Input journal', 'InputDiameter', 'Rear + PilotHeight + InputLength',
                       '-Rear - PilotHeight - InputLength', 'join', targets=[name])
            keyway(p, name, 'Input', '-Rear - PilotHeight - InputLength')
            p.add('solid.move', name='Sun phase', bodies=[name], axis=[0,0,1],
                  angle='InputAngle + 180 deg/18')
        if name == 'Planet':
            p.bore('FaceWidth', 'PlanetBore', targets=[name])
            p.add('solid.move', name='Planet rolling', bodies=[name], axis=[0,0,1], angle='PlanetAngle')
        p.finish(name, color)
        p.add('component.activate', component='root')
    p.add('occurrence.ground', occurrence='Ring:1', grounded=True)
    for _ in range(2):
        p.add('occurrence.copy', occurrence='Planet:1')
    p.add('component.create', name='Carrier', grounded=False)
    carrier(p)
    p.add('component.activate', component='root')
    coaxial_frame(p)
    # InputAngle sets the assembly's rest pose. The native motion study
    # advances both shafts and the three rolling planets from that pose.
    p.add('joint.as_built', type='revolute', name='Input', a='root', b='Sun:1')
    p.add('joint.as_built', type='revolute', name='Output', a='root', b='Carrier:1')
    p.add('joint.gear', a='Input', b='Output', ra=18, rb=72, internal=True)
    axis = dict(point=[0,0,0], z=[0,0,1], x=[1,0,0])
    for i in range(3):
        a = f'(OutputAngle + {120*i} deg)'
        joint = f'Spin {i+1}'
        p.add('joint.create', type='revolute', name=joint, flip=True,
              a=dict(occurrence='Carrier:1', **axis), b=dict(occurrence=f'Planet:{i+1}', **axis),
              offset_x=f'OrbitRadius*cos({a})', offset_y=f'OrbitRadius*sin({a})')
        p.add('joint.gear', a='Output', b=joint, ra=54, rb=18)
    p.add('motion.study', name='One input turn', steps=72,
          keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    return p


def bevel_frame(p):
    p.add('solid.box', name='Foot plate', length='Width', width='FootWidth', height='BaseThickness',
          corner=['-Width/2','-FootWidth/2','-AxisHeight'], body_name='Frame')
    p.add('solid.cylinder', name='Foot hole', operation='cut', diameter='MountHole',
          base=['-PitchX/2','-PitchY/2','-AxisHeight - 1 mm'], height='BaseThickness + 2 mm', targets=['Frame'])
    p.add('solid.pattern.rectangular', name='Four foot holes', features=['Foot hole'],
          dir1=[1,0,0], count1=2, spacing1='PitchX', dir2=[0,1,0], count2=2, spacing2='PitchY')
    for x,name in [('Width/2 - Wall','Input'),('-Width/2','Rear')]:
        p.add('solid.box', name=name+' upright', length='Wall', width='Width * 0.56',
              height='Height - BaseThickness', corner=[x,'-Width * 0.28','BaseThickness - AxisHeight'],
              operation='join', targets=['Frame'])
    p.add('solid.box', name='Bearing bridge', length='Width', width='Width*0.28', height='Wall',
          corner=['-Width/2','-Width*0.14','Top - Wall'], operation='join', targets=['Frame'])
    p.add('solid.cylinder', name='Motor spigot', axis='X', base=['Width/2',0,0], diameter='InputPilot',
          height='PilotHeight', operation='join', targets=['Frame'])
    p.add('solid.cylinder', name='Input bearing', axis='X', base=['Width/2 - Wall - 1 mm',0,0],
          diameter='InputDiameter + 0.1 mm', height='Wall + PilotHeight + 2 mm', operation='cut', targets=['Frame'])
    p.cylinder('Output register', 'OutputPilot', 'PilotHeight + Wall', 'Top - Wall', 'join', targets=['Frame'])
    p.cylinder('Output bearing', 'OutputDiameter + 0.1 mm', 'Wall + PilotHeight + 2 mm',
               'Top - Wall - 1 mm', 'cut', targets=['Frame'])
    p.finish('Frame', '#446780', material='Aluminum')


def right_angle_reducer(d):
    distance = math.hypot(16,32)/2
    p = Part(**d, AxisHeight='(Height + BaseThickness)/2', Top='Height - AxisHeight',
             Module='Width/44', FaceWidth='4*Module', HubLength='Module*2', Wall='Module*2.5',
             ConeDistance=f'Module*{distance}', Chamfer='Module*0.15',
             ToeFactor='(ConeDistance - FaceWidth)/ConeDistance', ToeModule='Module*ToeFactor',
             DriverBore='InputDiameter', DrivenBore='OutputDiameter')
    angles(p, '32/16', '-InputAngle / Ratio')
    for name, end, teeth, mate, start in [('Driver','Input',16,32,'Width/2 + PilotHeight'),
                                          ('Driven','Output',32,16,'Top + PilotHeight')]:
        p.add('component.create', name=name, grounded=False)
        angle = math.atan(teeth/mate)
        blank(p, name, angle)
        cut(p, name, teeth, angle, 0, distance, 4)
        p.cylinder(end+' journal', end+'Diameter', f'{start} + {end}Length - {name}Front',
                   name+'Front', 'join', targets=[name])
        keyway(p, name, end, start)
        if name == 'Driver':
            p.add('solid.move', name='Input axis', bodies=[name], axis=[0,1,0], angle='90 deg')
            p.add('solid.move', name='Input rotation', bodies=[name], axis=[1,0,0], angle='InputAngle')
            p.finish(name,'#d9a04f')
        else:
            p.add('solid.move', name='Output phase', bodies=[name], axis=[0,0,1],
                  angle='180 deg + 180 deg/32 + OutputAngle')
            p.finish(name,STEEL)
        p.add('component.activate', component='root')
    bevel_frame(p)
    for name, joint, z, x in [('Driver','Input',[1,0,0],[0,1,0]), ('Driven','Output',[0,0,1],[1,0,0])]:
        axis = dict(point=[0,0,0], z=z, x=x)
        p.add('joint.create', name=joint, type='revolute', a=dict(occurrence='root', **axis),
              b=dict(occurrence=name+':1', **axis), flip=True)
    p.add('joint.gear', a='Input', b='Output', ra=16, rb=32)
    p.add('motion.study', name='One input turn', steps=72,
          keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    return p

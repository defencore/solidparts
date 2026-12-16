"""Build split supports and small mounted bearings. Dimensions in millimetres."""
import sys
from math import cos, dist, isclose, radians, sin

from component import build
from configure_pairs import read
from enclosure_parts import angle, box, drill
from hardware import hexagon, profile
from motion import CHROME, ROOT, STEEL, Part, run
from special_bearings import polymer

GROUP = 'motion/shaft-supports'
SK = 'sk-shaft-support'
SHF = 'shf-shaft-support'
KP = 'kp-pillow-block'
KFL = 'kfl-flange-unit'


def blank(p, name, points, depth, z=0, join=False):
    p.add('sketch.create', name=name + ' outline', plane='XY', offset=z)
    p.add('sketch.line', points=points, closed=True, infer=False)
    p.add('sketch.finish')
    op = dict(operation='join', targets=['Housing']) if join else dict(body_name='Housing')
    p.add('solid.extrude', name=name, distance=depth, **op)


def bolt_holes(p, flange):
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        x = sign + 'MountPitch/2'
        if flange:
            drill(p, 'Housing', [x, 0, -1], 'MountHole', 'Foot + 2 mm', side + ' fixing')
        else:
            drill(p, 'Housing', [x, '-AxisHeight - 1 mm', 'Depth/2'], 'MountHole',
                  'Foot + 2 mm', side + ' fixing', 'Y')


def split_support(d):
    flange = 'AxisHeight' not in d
    p = Part(**d, Corner='BodyWidth/18', Top='Height/2' if flange else 'Height - AxisHeight',
             ScrewY='(Top + Bore/2)/2', Head='Bolt * 1.85', Lug='(Width - MountPitch)/2', EdgeBreak='Bore * 0.03')
    if flange:
        box(p, 'Housing', ['-BodyWidth/2', '-Top', 0], 'BodyWidth', 'Height', 'Depth')
        blank(p, 'Flange', [
            ['-Width/2', 'Corner-Lug'], ['Corner-Width/2', '-Lug'],
            ['Width/2-Corner', '-Lug'], ['Width/2', 'Corner-Lug'],
            ['Width/2', 'Lug-Corner'], ['Width/2-Corner', 'Lug'],
            ['Corner-Width/2', 'Lug'], ['-Width/2', 'Lug-Corner']], 'Foot', join=True)
    else:
        blank(p, 'Pedestal', [
            ['-Width/2', '-AxisHeight'], ['Width/2', '-AxisHeight'],
            ['Width/2', 'Foot - AxisHeight'], ['BodyWidth/2', 'Foot - AxisHeight'],
            ['BodyWidth/2', 'Top - Corner'], ['BodyWidth/2 - Corner', 'Top'],
            ['Corner - BodyWidth/2', 'Top'], ['-BodyWidth/2', 'Top - Corner'],
            ['-BodyWidth/2', 'Foot - AxisHeight'], ['-Width/2', 'Foot - AxisHeight']], 'Depth')
    bolt_holes(p, flange)
    p.bore('Depth')
    p.chamfer('Shaft entry bevels', [(d['Bore'], 0), (d['Bore'], d['Depth'])])
    box(p, 'Housing', ['-Gap/2', 0, -1], 'Gap', 'Top + 1 mm', 'Depth + 2 mm',
        'Pinch slit', 'cut')
    drill(p, 'Housing', [0, 'ScrewY', 'Depth/2'], 'Bolt * 1.1', 'BodyWidth/2 + 1 mm',
          'Clearance ear', 'X')
    if not flange:
        drill(p, 'Housing', ['BodyWidth/2-Bolt', 'ScrewY', 'Depth/2'], 'Head',
              'Bolt + 1 mm', 'Cap seat', 'X')
    drill(p, 'Housing', ['-BodyWidth/2 - 1 mm', 'ScrewY', 'Depth/2'], 'Bolt',
          'BodyWidth/2 + 1 mm', 'Threaded ear', 'X')
    top = d['Height'] - d.get('AxisHeight', d['Height']/2)
    p.add('solid.thread', name='Pinch thread', modeled=True, tip='both',
          face=[-d['BodyWidth']/4, (top+d['Bore']/2+d['Bolt'])/2, d['Depth']/2])
    p.finish('Housing', '#b4c1cb', material='Aluminum')
    return p


def supports(slug):
    flange = slug == SHF
    if flange:
        series, name = 'SHF', 'SHF flanged shaft support'
        fields = 'Bore Width Depth Foot Height BodyWidth MountPitch MountHole Bolt Gap'
        rows = [(d, 43, 10, 5, 24, 20, 32, 5.5, 4, 1.2) for d in (8, 6, 10)] + [
            (12, 47, 13, 7, 28, 25, 36, 5.5, 4, 1.5),
            (16, 50, 16, 8, 31, 28, 40, 5.5, 4, 1.5),
            (20, 60, 20, 8, 37, 34, 48, 7, 5, 2)]
    else:
        series, name = 'SK', 'SK pedestal shaft support'
        fields = 'Bore AxisHeight Width Depth Height Foot BodyWidth MountPitch MountHole Bolt Gap'
        rows = [(d, 20, 42, 14, 32.8, 6, 18, 32, 5.5, 4, 1.2) for d in (8, 6, 10)] + [
            (12, 23, 42, 14, 37.5, 6, 20, 32, 5.5, 4, 1.5),
            (16, 27, 48, 16, 44, 8, 25, 38, 5.5, 4, 1.5),
            (20, 31, 60, 20, 51, 10, 30, 45, 6.6, 5, 2)]
    seat = {'Hole spacing': 'MountPitch', 'Hole diameter': 'MountHole',
            'Mounting thickness': 'Foot', 'Clamp screw': lambda d: f"M{d['Bolt']}"}
    if not flange:
        seat['Axis height'] = 'AxisHeight'
    rows = [dict(zip(fields.split(), row, strict=True)) for row in rows]
    build(GROUP, slug, name, split_support, rows,
          standard=series, options={'Bore': 'Bore', 'Model': lambda d: series + str(d['Bore'])},
          specs={'Width': 'Width', 'Height': 'Height', 'Depth': 'Depth', 'Material': 'Aluminum'},
          seat=seat,
          notes={'Bore': 'Nominal diameter of the fixed guide shaft.',
                 'Bolt': 'Metric pinch screw diameter. One ear has clearance, the other is tapped.',
                 'MountPitch': 'Distance between mounting hole centers.'},
          description=('Split guide rod clamp with two flange ears.' if flange else
                       'Split guide rod clamp with two mounting feet and a recessed pinch screw seat.'),
          application=('Fix the end of a linear shaft perpendicular to a printer or CNC side panel.' if flange else
                       'Support a fixed guide rod parallel to a machine base or printer frame.'),
          principle='Set Bore to the shaft diameter. Match MountPitch to the frame holes. '
                    'The cross screw closes the slit. Fasteners and clamping deformation are omitted. '
                    'Check the mounting dimensions of your particular support before drilling.',
          keywords=['CNC', '3D printer', 'shaft holder', 'linear shaft clamp', 'опора вала',
                    'опора валу', 'тримач вала', 'кріплення напрямного валу', 'ЧПК', 'кінцева опора',
                    'фланцева опора' if flange else 'горизонтальна опора'])
    verify(slug)


def verify(slug):
    bearing = slug in (KP, KFL)
    for path in (ROOT / 'shaft-supports' / slug).rglob('*.sc'):
        dims = {v['name']: float(v['expr'].split()[0]) for v in read(path)['params']
                if v['name'] in ('Width', 'Height', 'Bore', 'MountPitch', 'MountHole', 'Insert')}
        p = Part()
        views = []
        for step in range(3 if bearing else 2):
            if step:
                edits = {'Width': f"{dims['Width']+step} mm", 'Bore': f"{dims['Bore']+.2*step} mm"}
                if bearing:
                    edits['ShaftAngle'] = ('90 deg', '-37 deg')[step-1]
                p.add('parameters.change', changes=edits)
            views.append(len(p.steps))
            p.add('inspect.measure')
            p.add('inspect.interference')
            p.add('model.faces', body='Housing')
            if bearing:
                p.add('model.faces', body='Inner ring')
            else:
                p.add('model.threads')
        records = run(p.steps, '--in', path)
        for i, index in enumerate(views):
            data, _, faces, insert = records[index:index+4]
            assert all(b['closed'] and b['volume_mm3'] > 0 and b['kernel']['shells'] == 1
                       for b in data['bodies']), path
            boxes = {b['name']: b['bbox'] for b in data['bodies']}
            housing = boxes['Housing']
            for j, size in enumerate([dims['Width'] + i, dims['Height']]):
                assert isclose(housing['max'][j]-housing['min'][j], size, abs_tol=.001), path
            for side in (-1, 1):
                assert any(isclose(c['origin'][0], side*dims['MountPitch']/2, abs_tol=.001)
                           and isclose(2*c['radius'], dims['MountHole'], abs_tol=.001)
                           for face in faces['faces'] if (c := face.get('cylinder'))), path
            bore = dims['Bore']+.2*i
            assert any(isclose(2*c['radius'], bore, abs_tol=.001)
                       for face in (insert if bearing else faces)['faces'] if (c := face.get('cylinder'))), path
            if not bearing:
                assert len(insert['threads']) == 1 and insert['threads'][0]['internal'], path
                continue
            turn = radians((5,90,-37)[i])
            assert any(dist(c['axis'][:2], [cos(turn),sin(turn)]) < .001
                       for face in insert['faces'] if (c := face.get('cylinder'))), path
            pitch = (dims['Insert'] + bore)/2
            orbit = turn/2 * (1 - (dims['Insert'] - bore)*.275/pitch)
            ball = boxes['Ball 1']
            center = [(a+b)/2 for a,b in zip(ball['min'],ball['max'])]
            assert dist(center[:2], [pitch*cos(orbit)/2, pitch*sin(orbit)/2]) < .001, path


def locking_screws(p, d):
    names = []
    for tag, axis in [('X',[0,1,0]), ('Y',[-1,0,0])]:
        # Turn the small fasteners along Z before seating them in the collar.
        name = 'Lock screw '+tag
        p.cylinder(name+' blank','LockHole','ScrewLength','Bore/2',body_name=name)
        p.steps.extend(hexagon(name+' socket','HexKey','Bore/2+ScrewLength-SocketDepth'))
        p.add('solid.extrude',name=name+' drive',distance='SocketDepth+1 mm',
              operation='cut',targets=[name])
        p.add('solid.thread',name=name+' thread',modeled=True,tip='start',
              face=[d['LockHole']/2,0,d['Bore']/2+1])
        p.add('solid.move',name=name+' installation',bodies=[name],axis=axis,
              angle=90,translate=[0,0,'LockZ'])
        names.append(name)
    p.finish(names,'#465260')
    return names


def bearing_seal(p, side, edge, direction):
    # Turn the seal as one piece, with a stepped rim and a narrow inner lip.
    name = side+' seal'
    section = [('OuterID/2',.08), ('OuterID/2',.56), ('OuterID/2-BallDiameter*.07',.56),
               ('OuterID/2-BallDiameter*.07',.43), ('InnerOD/2+BallDiameter*.10',.43),
               ('InnerOD/2+0.10 mm',.68), ('InnerOD/2+0.02 mm',.62),
               ('InnerOD/2+BallDiameter*.06',.17), ('OuterID/2-BallDiameter*.07',.17),
               ('OuterID/2-BallDiameter*.07',.08)]
    p.steps.extend(profile(name+' section',[(r,f'-{edge}+({direction*t}) mm') for r,t in section]))
    p.add('solid.revolve',name=name,axis='Z',body_name=name)


def mounted_bearing(d):
    flange = 'AxisHeight' not in d
    p = Part(**d, OD='Height' if flange else '2*(Height-AxisHeight)',
             PitchDiameter='(Insert+Bore)/2', BallDiameter='(Insert-Bore)*0.275',
             InnerOD='PitchDiameter - 0.74*BallDiameter', OuterID='PitchDiameter + 0.74*BallDiameter',
             Front='Depth/2+RingWidth/2', Back='Depth/2-RingWidth/2',
             LockZ='Front+(Collar-RingWidth)*.55', EdgeBreak='0.07*BallDiameter',
             CastDepth='Depth' if flange else 'RingWidth + 1.4 mm',
             CageWidth='1.16*BallDiameter', ScrewLength='max(3 mm, LockHole)',
             HexKey='max(1.3 mm, LockHole/2)', SocketDepth='0.42*LockHole')
    angle(p, 'ShaftAngle', '5 deg')
    angle(p, 'CageAngle', 'ShaftAngle/2 * (1 - BallDiameter/PitchDiameter)')
    p.cylinder('Housing boss', 'OD', 'CastDepth', '(Depth-CastDepth)/2', body_name='Housing')
    if flange:
        # Tangents between the central boss and the two rounded mounting lugs.
        p.add('parameters.add', name='Lug', expression='(Width - MountPitch)/2')
        angle(p, 'Slope', 'asin((OD - 2*Lug)/MountPitch)')
        for sign, tag in [('', 'Right'), ('-', 'Left')]:
            p.add('solid.cylinder', name=tag + ' ear', base=[sign+'MountPitch/2',0,0],
                  diameter='2*Lug', height='Foot', operation='join', targets=['Housing'])
            x1, x2 = sign+'OD/2*sin(Slope)', sign+'(MountPitch/2 + Lug*sin(Slope))'
            blank(p, tag + ' web', [[x1, 'OD/2*cos(Slope)'], [x2, 'Lug*cos(Slope)'],
                                   [x2, '-Lug*cos(Slope)'], [x1, '-OD/2*cos(Slope)']], 'Foot', join=True)
    else:
        box(p, 'Housing', ['-Width/2', '-AxisHeight', 0], 'Width', 'Foot', 'Depth', 'Mounting foot')
        blank(p, 'Pedestal web', [['-OD*.6','Foot-AxisHeight'],['OD*.6','Foot-AxisHeight'],
                                 ['OD*.45',0],['-OD*.45',0]],'CastDepth', '(Depth-CastDepth)/2', True)
    bolt_holes(p, flange)
    p.bore('Depth', 'Insert + 0.05 mm')
    p.finish('Housing', '#9ba6b1', material='Aluminum')

    p.cylinder('Outer blank', 'Insert', 'RingWidth', 'Back', body_name='Outer ring')
    p.bore('Depth', 'OuterID', targets=['Outer ring'])
    p.cylinder('Locking collar', 'InnerOD', 'Collar', 'Back', body_name='Inner ring')
    p.bore('Depth + Collar', targets=['Inner ring'])
    back = (d['Depth']-d['RingWidth'])/2
    p.chamfer('Bore edges', [(d['Bore'],back), (d['Bore'],back+d['Collar'])])
    for axis in ('X', 'Y'):
        drill(p, 'Inner ring', [0, 0, 'LockZ'], 'LockHole', 'InnerOD/2+1 mm',
              axis+' set screw seat', axis)
    for ring in ('Inner ring', 'Outer ring'):
        p.add('solid.torus', name=ring+' raceway', operation='cut', targets=[ring],
              major='PitchDiameter/2', minor='BallDiameter*.51', center=[0,0,'Depth/2'])
    screws = locking_screws(p,d)
    p.add('solid.move', name='Collar rotation', bodies=['Inner ring',*screws], axis=[0,0,1], angle='ShaftAngle')
    p.finish('Inner ring', CHROME)
    p.finish('Outer ring', STEEL)
    p.cylinder('Cage blank','PitchDiameter+.32*BallDiameter','CageWidth',
               '(Depth-CageWidth)/2',body_name='Cage')
    p.bore('Depth','PitchDiameter-.32*BallDiameter',targets=['Cage'])
    p.add('solid.sphere',name='Ball pocket',operation='cut',targets=['Cage'],
          center=['PitchDiameter/2',0,'Depth/2'],diameter='1.04*BallDiameter')
    p.add('solid.pattern.circular', name='Eight cage seats',features=['Ball pocket'],axis='Z',count=8)
    p.finish('Cage','#cf963f')
    p.add('solid.sphere', name='Rolling element', operation='new', body_name='Ball 1',
          center=['PitchDiameter/2', 0, 'Depth/2'], diameter='BallDiameter')
    p.add('solid.pattern.circular', name='Ball set', bodies=['Ball 1'], axis='Z', count=8,
          body_name_template='Ball {i}', body_name_start=2)
    balls = [f'Ball {i}' for i in range(1,9)]
    p.add('solid.move', name='Ball orbit', bodies=[*balls,'Cage'], axis=[0,0,1], angle='CageAngle')
    p.finish(balls, CHROME, .14)
    bearing_seal(p,'Front','Front',1)
    bearing_seal(p,'Rear','Back',-1)
    polymer(p, ['Front seal','Rear seal'], 'Seal rubber', '#21232a', 1.2)
    return p


def bearings(slug):
    flange = slug == KFL
    series = 'KFL' if flange else 'KP'
    if flange:
        fields = 'Bore Width Height Depth MountPitch MountHole Foot Collar RingWidth Insert LockHole'
        rows = [(8,48,27,8.5,36,5,4,11.25,7,22,2.5), (10,60,36,11.5,45,7,5.5,13.75,8,26,3),
                (12,63,38,11.5,48,7,5.5,14.25,8,28,3), (15,67,42,13,53,7,6.5,16.5,9,32,4),
                (17,71,46,14,56,7,7,17.5,10,35,4), (20,90,55,16,71,10,8,21,12,42,5)]
    else:
        fields = 'Bore AxisHeight Width Depth MountPitch MountHole Foot Height Collar RingWidth Insert LockHole'
        rows = [(8,15,55,13,42,4.8,5,29,14,7,22,3), (10,18,67,16,53,7,6,35,14,8,26,3),
                (12,19,71,16,56,7,6,38,14.5,8,28,3), (15,22,80,16,63,7,7,43,16.5,9,32,4),
                (17,24,85,18,67,7,7,47,17.5,10,35,4), (20,28,100,20,80,10,9,55,21,12,42,5)]
    rows = [dict(zip(fields.split(), row, strict=True)) for row in rows]
    codes = {r['Bore']:series+n for r,n in zip(rows,['08','000','001','002','003','004'],strict=True)}
    seat = {'Hole spacing':'MountPitch','Hole diameter':'MountHole','Mounting thickness':'Foot',
            'Housing depth':'Depth','Insert diameter':'Insert'}
    if not flange:
        seat['Axis height'] = 'AxisHeight'
    build(GROUP, slug, 'KFL miniature flange bearing' if flange else 'KP miniature pillow block',
          mounted_bearing, rows, standard=series, bodies=16,
          options={'Bore':'Bore','Model':lambda d:codes[d['Bore']]},
          specs={'Width':'Width','Height':'Height','Material':'Aluminum / steel',
                 'Pitch diameter':lambda d:f"{(d['Insert']+d['Bore'])/2:g} mm",
                 'Ball diameter':lambda d:f"{(d['Insert']-d['Bore'])*.275:g} mm",
                 'Lock screws':lambda d:f"2 × M{d['LockHole']:g} × {max(3,d['LockHole']):g} mm",
                 'Hex key':lambda d:f"{max(1.3,d['LockHole']/2):g} mm"},
          seat=seat, notes={'ShaftAngle':'Turn the collar and orbit the balls in degrees.',
                           'Collar':'Overall axial length of the extended inner ring.',
                           'MountPitch':'Center distance between mounting holes.'},
          description='An eight-ball bearing with a pocketed cage, two lip seals and two radial socket screws in the extended inner ring.',
          application=('Support a rotating shaft through a panel.' if flange else
                       'Align a rotating shaft above the bed of a small machine.'),
          principle='Vary ShaftAngle to rotate the inner ring and both locking screws. Hide the seals to follow the cage and eight balls. '
                    'The cage angle follows the ball diameter and pitch circle. The study uses an aligned shaft and tracks ball centers. '
                    'Check mounting dimensions, tap sizes and screw lengths against your insert.',
          keywords=['корпусний підшипник', 'опора вала', 'підшипниковий вузол', 'підшипник у корпусі',
                    'фланцевий підшипник' if flange else 'опорний підшипник',
                    'bearing unit', 'mounted ball bearing', 'CNC'])
    verify(slug)


if __name__ == '__main__':
    for name in sys.argv[1:] or [SK, SHF, KP, KFL]:
        if name in (SK, SHF):
            supports(name)
        elif name in (KP, KFL):
            bearings(name)
        else:
            raise ValueError(name)

"""Build editable rotating hardware with the native SolidCraft CLI."""
import math
import sys

from component import build
from couplings import lock
from hardware import mm
from motion import BLACK, CHROME, ROOT, STEEL, Part, run
from reducers import inline_reducer, right_angle_reducer, seat_planets, verify_reducer
from shafts import KEYWAYS
from special_bearings import polymer

HUBS = ['Input hub', 'Output hub']
SEATS = {'Input bore': 'InputBore', 'Output bore': 'OutputBore'}
# Input shaft, output shaft, outer diameter and length of the coupling in mm.
PAIRS = [(8, 10, 30, 42), (5, 6, 20, 30), (6, 8, 24, 36), (10, 10, 30, 42),
         (12, 14, 38, 52), (16, 20, 52, 68)]
TURN = 'Rotation of the driving shaft. Enter a positive or negative angle in degrees.'


def hub(p, end, base, diameter, length, screw, plate=None):
    body = end + ' hub'
    p.cylinder(end + ' socket', diameter, length, base, body_name=body)
    if plate is not None:
        p.cylinder(end + ' plate', 'Outside', 'PlateThickness', plate, 'join', targets=[body])
    p.cylinder(end + ' seat', end + 'Bore', length + ' + 2 mm', f'({base}) - 1 mm',
               'cut', targets=[body])
    if screw is not None:
        lock(p, end + ' lock', diameter + '/2', screw)
    return body


def universal_joint(d):
    # Both yokes locate on the same origin. Only the driven yoke pivots around Y.
    p = Part(**d, Offset='Outside * 0.43', Socket='Length / 2 - Offset',
             EarWidth='Outside * 0.38', EarWall='Outside * 0.15', ForkGap='Outside * 0.58',
             CrossSpan='ForkGap + 1.40 * EarWall', CupOutside='Outside*0.238',
             CupLength='EarWall*0.80', RingWidth='EarWall*0.12',
             RingOutside='CupOutside+Outside*0.02')
    p.add('parameters.add', name='JointAngle', unit='deg', expression='15 deg', favorite=True)
    p.add('parameters.add', name='InputAngle', unit='deg', expression='5 deg')
    # The lug axes stay perpendicular. Evaluate the small phase correction
    # instead of atan(tan(InputAngle)/cos(Bend)) to keep all four quadrants.
    p.add('parameters.add', name='Bend', unit='deg',
          expression='max(-20 deg, min(20 deg, JointAngle))')
    p.add('parameters.add', name='CrossAngle', unit='deg',
          expression='atan(tan(Bend) * sin(InputAngle))')
    p.add('parameters.add', name='OutputAngle', unit='deg',
          expression='InputAngle + atan((1 - cos(Bend))*sin(InputAngle)*cos(InputAngle) / '
                     '(cos(Bend)*cos(InputAngle)^2 + sin(InputAngle)^2))')
    yokes = [[body] for body in HUBS]
    caps, clips, screws = [], [], []
    for i, (end, base, bottom) in enumerate([('Input', '-Length/2', '-Offset'),
                                             ('Output', 'Offset', 0)]):
        body = hub(p, end, base, 'Outside', 'Socket', None)
        level = base+' + Socket/2'
        # Use the major diameter of the M4 thread around the installed screw.
        p.add('solid.cylinder',name=end+' lock',axis='Y',diameter=4,operation='cut',
              targets=[body],base=[0,0,level],height='Outside/2+1 mm')
        z = (1 if i else -1) * (d['Length']/4+.215*d['Outside'])
        p.add('solid.thread',name=end+' tap',face=[2,.35*d['Outside'],z],
              designation='M4',modeled=False)
        axis = 'XY'[i]
        # A turned tip is tangent to the two straight sides of each lug.
        for j, edge in enumerate(['-ForkGap/2-EarWall', 'ForkGap/2'], 1):
            corner, center, span = ['-EarWidth/2']*2 + [bottom], [0, 0, 0], ['EarWidth']*2
            corner[i] = center[i] = edge
            span[i] = 'EarWall'
            p.add('solid.box', name=f'{end} ear {j}', corner=corner, length=span[0],
                  width=span[1], height='Offset', operation='join', targets=[body])
            p.add('solid.cylinder', name=f'{end} tip {j}', axis=axis, diameter='EarWidth',
                  height='EarWall', base=center, operation='join', targets=[body])
        origin = [0, 0, 0]
        origin[i] = '-Outside/2'
        p.add('solid.cylinder', name=end + ' pivots', axis=axis, base=origin, height='Outside',
              diameter='CupOutside', operation='cut', targets=[body])
        for side, expr in [('low','-'),('high','')]:
            def point(distance):
                base = [0,0,0]
                base[i] = expr+'(ForkGap/2+'+distance+')'
                return base
            cup = end+' '+side+' cup'
            clip = end+' '+side+' ring'
            caps.append(cup)
            clips.append(clip)
            yokes[i].extend([cup,clip])
            low = side=='low'
            p.add('solid.cylinder',name=cup,body_name=cup,axis=axis,diameter='CupOutside',
                  base=point('CupLength' if low else '0 mm'),height='CupLength')
            p.add('solid.cylinder',name=cup+' bore',operation='cut',targets=[cup],axis=axis,
                  diameter='PinDiameter+Clearance',base=point('EarWall*0.74' if low else '-1 mm'),
                  height='EarWall*0.74+1 mm')
            edge = 'CupLength+RingWidth' if low else 'CupLength'
            p.add('solid.cylinder',name=clip+' groove',axis=axis,diameter='RingOutside',
                  base=point(edge),height='RingWidth',operation='cut',targets=[body])
            p.add('solid.cylinder',name=clip,body_name=clip,axis=axis,
                  base=point(edge),height='RingWidth',diameter='RingOutside')
            p.add('solid.cylinder',name=clip+' opening',axis=axis,
                  base=point(edge+('+1 mm' if low else '-1 mm')),height='RingWidth+2 mm',
                  diameter='CupOutside*0.79',operation='cut',targets=[clip])
            corner = point(edge+('+1 mm' if low else '-1 mm'))
            corner[1-i] = '-EarWall/9'
            span = ['EarWall*2/9']*2
            span[i]='RingWidth+2 mm'
            p.add('solid.box',name=clip+' split',corner=corner,length=span[0],width=span[1],
                  height='EarWidth',operation='cut',targets=[clip])
        screw = end+' set screw'
        screws.append(screw)
        yokes[i].append(screw)
        p.add('solid.cylinder',name=screw,body_name=screw,axis='Y',diameter=3.95,
              base=[0,end+'Bore/2',level],height='(Outside-'+end+'Bore)/2-0.5 mm')
        p.add('solid.box',name=screw+' slot',corner=[-3,'Outside/2-1.3 mm',level+'-0.35 mm'],
              length=6,width=2,height=.7,operation='cut',targets=[screw])
    p.cylinder('Cross center', 'Outside * 0.38', 'Outside * 0.25', '-Outside/8', body_name='Cross')
    for i, axis in enumerate('XY'):
        origin = [0, 0, 0]
        origin[i] = '-CrossSpan/2'
        p.add('solid.cylinder', name=axis + ' trunnions', axis=axis, base=origin, height='CrossSpan',
              diameter='PinDiameter', operation='join', targets=['Cross'])
    p.add('solid.move', name='Cross tilt', bodies=['Cross'], axis=[1,0,0], angle='CrossAngle')
    p.add('solid.move', name='Input rotation', bodies=yokes[0]+['Cross'], axis=[0,0,1], angle='InputAngle')
    p.add('solid.move', name='Driven rotation', bodies=yokes[1], axis=[0,0,1], angle='OutputAngle')
    p.add('solid.move', name='Articulation', bodies=yokes[1], axis=[0,1,0], angle='Bend')
    p.finish(HUBS, STEEL)
    p.finish(caps, CHROME)
    p.finish(clips+screws, BLACK)
    p.finish('Cross', '#b88945')
    return p


def verify_universal_joint():
    """Check both bend limits, including a phase with nonzero cross tilt."""
    for path in (ROOT / 'couplings' / 'universal-joint').rglob('*.sc'):
        p = Part()
        for bend, phase in [(15, 5), (-20, 0), (20, 45), (20, 90)]:
            p.add('parameters.change', changes={'JointAngle': f'{bend} deg', 'InputAngle': f'{phase} deg'})
            p.add('inspect.interference')
        results = run(p.steps, '--in', path)
        assert all(not edit['errors'] for edit in results[::2]), path


def sector(p, body, name, direction, half_angle, inner, bottom, height, count):
    """Use radial flanks so the side clearance remains angular as Outside changes."""
    def point(angle, radius):
        a = math.radians(direction + angle)
        return [f'Outside * {radius * f(a):.12f}' for f in (math.cos, math.sin)]
    outline = [point(-half_angle, inner)]
    outline.extend(point(i*half_angle/4, .493) for i in range(-4, 5))
    outline.append(point(half_angle, inner))
    p.add('sketch.create', name=name + ' outline', plane='XY', offset=bottom)
    p.add('sketch.line', closed=True, infer=False, points=outline)
    p.add('sketch.finish')
    p.add('solid.extrude', name=name, distance=height, operation='join', targets=[body])
    p.add('solid.pattern.circular', name=name + ' array', features=[name], axis='Z', count=count)


def jaw_coupling(d):
    p = Part(**d, Socket='(Length - SpiderWidth - 2 * Gap) / 2', JawLength='SpiderWidth + Gap')
    p.add('parameters.add', name='InputAngle', unit='deg', expression='5 deg')
    p.add('component.create', name='Coupling', grounded=False)
    for end, base, z, angle in [('Input', '0 mm', 'Socket', 0),
                                ('Output', 'Length-Socket', 'Socket+Gap', 60)]:
        body = hub(p, end, base, 'Outside', 'Socket', base + ' + Socket/2')
        sector(p, body, end + ' jaw', angle, 15, .31, z, 'JawLength', 3)
    p.cylinder('Spider core', 'Outside * 0.56', 'SpiderWidth', 'Socket+Gap', body_name='Spider')
    p.cylinder('Spider opening', 'Outside * 0.32', 'SpiderWidth+2 mm', 'Socket+Gap-1 mm',
               'cut', targets=['Spider'])
    sector(p, 'Spider', 'Spider arm', 30, 14.5, .25, 'Socket+Gap', 'SpiderWidth', 6)
    p.add('solid.move', name='Drive jaws and spider', bodies=HUBS+['Spider'], axis=[0,0,1], angle='InputAngle')
    p.finish(HUBS, STEEL, material='Aluminum')
    polymer(p, ['Spider'], 'Polyurethane insert', '#d95a26', 1.2)
    p.add('component.activate', component='root')
    p.add('joint.as_built', type='revolute', name='Input', a='root', b='Coupling:1')
    p.add('motion.study', name='One input turn', steps=72,
          keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    return p


def lining(p, base):
    p.cylinder('Friction ring', 'LiningOD', 'Thickness', base, body_name='Lining')
    p.cylinder('Inner clearance', 'LiningID', 'Thickness + 2 mm', f'({base}) - 1 mm',
               'cut', targets=['Lining'])
    p.add('solid.box', name='Radial relief', operation='cut', targets=['Lining'],
          corner=['LiningID / 2 - 1 mm', '-Thickness / 3', f'({base}) + Thickness * 0.7'],
          length='(LiningOD-LiningID)/2 + 2 mm', width='Thickness * 2/3', height='Thickness')
    p.add('solid.pattern.circular', name='Relief grooves', features=['Radial relief'], axis='Z', count=8)
    polymer(p, ['Lining'], 'Friction composite', '#834b2e', 1.8)


def friction_lining(d):
    p = Part(**d)
    lining(p, 0)
    return p


def disc_clutch(d):
    p = Part(**d, HubDiameter='LiningID * 0.88', SeatDepth='HubLength + PlateThickness',
             Outside='LiningOD + 2 mm', OutputFace='SeatDepth + Thickness + max(Gap, 0 mm)',
             Length='OutputFace + SeatDepth')
    p.add('parameters.add', name='InputAngle', unit='deg', expression='5 deg')
    p.add('parameters.add', name='ReleasedAngle', unit='deg', expression='5 deg')
    p.add('parameters.add', name='OutputAngle', unit='deg',
          expression='if(max(Gap, 0 mm) / 1 mm, ReleasedAngle, InputAngle)')
    for end, face, z in [('Input', 'HubLength', '0 mm'), ('Output', 'OutputFace', 'OutputFace')]:
        screw = 'HubLength/2' if end == 'Input' else 'Length - HubLength/2'
        hub(p, end, z, 'HubDiameter', 'SeatDepth', screw, plate=face)
    lining(p, 'SeatDepth')
    p.add('solid.move', name='Lined plate rotation', bodies=['Input hub','Lining'], axis=[0,0,1], angle='InputAngle')
    p.add('solid.move', name='Clutch output', bodies=['Output hub'], axis=[0,0,1], angle='OutputAngle')
    p.finish(HUBS, STEEL)
    return p


def two_piece_collar(d):
    p = Part(**d, ScrewOffset='(Bore + Outside)/4 - 0.5 mm')
    for side, edge in [('Base', '-Gap/2'), ('Cap', '-Outside + Gap/2')]:
        # Make one half of the collar per body, including the space for clamping.
        p.cylinder(side + ' blank', 'Outside', 'Width', body_name=side)
        p.add('solid.box', name=side + ' split', corner=['-Outside/2 - 1 mm', edge, -1],
              length='Outside + 2 mm', width='Outside', height='Width + 2 mm',
              operation='cut', targets=[side])
        p.bore('Width', targets=[side])
        for label, x in [('Left', '-ScrewOffset'), ('Right', 'ScrewOffset')]:
            if side == 'Base':
                p.add('solid.hole', name=label + ' clamp thread', position=[x, '-Gap/2', 'Width/2'],
                      direction=[0, -1, 0], thread='M4', thread_class='6H', modeled=False)
            else:
                for name, y, size in [('clearance', 0, 4.5), ('counterbore', '4 mm', 7.8)]:
                    p.add('solid.cylinder', name=label + ' ' + name, operation='cut', targets=[side],
                          diameter=size, axis='Y', base=[x, y, 'Width/2'], height='Outside / 2')
        p.finish(side, '#596370')
    return p


def flanged_collar(d):
    p = Part(**d, Barrel='Width - FlangeThickness')
    p.cylinder('Collar blank', 'Outside', 'Barrel', body_name='Collar')
    p.cylinder('Stop flange', 'FlangeDiameter', 'FlangeThickness', 'Barrel', 'join')
    p.bore('Width')
    p.chamfer('Lead-ins', [(d['Outside'], 0), (d['FlangeDiameter'], d['Width'])] +
               [(d['Bore'], z) for z in (0, d['Width'])], '0.3 mm')
    lock(p, 'Radial lock', 'Outside/2', 'Barrel/2')
    p.finish('Collar', BLACK)
    return p


def key_stock(d):
    p = Part(**d)
    p.add('solid.box', name='Rectangular stock', body_name='Key stock', length='Length',
          width='Width', height='Height', corner=[0, '-Width/2', 0])
    p.add('solid.chamfer', name='Break longitudinal edges', distance='min(Width, Height) / 12',
          edges=[[d['Length']/2, y, z] for y in (-d['Width']/2, d['Width']/2) for z in (0, d['Height'])])
    p.finish('Key stock', STEEL)
    return p


def stepped_shaft(d):
    p = Part(**d, BodyLength='Length - InputLength - OutputLength')
    for label, x, diameter, length, op in [
            ('Input journal', 0, 'InputDiameter', 'InputLength', 'new'),
            ('Shoulder', 'InputLength', 'Diameter', 'BodyLength', 'join'),
            ('Output journal', 'Length - OutputLength', 'OutputDiameter', 'OutputLength', 'join')]:
        p.add('solid.cylinder', name=label, axis='X', base=[x, 0, 0], diameter=diameter, height=length,
              operation=op, **({'body_name': 'Stepped shaft'} if op == 'new' else {}))
    p.add('solid.chamfer', name='Entry chamfers', distance='min(InputDiameter,OutputDiameter)/16',
          edges=[[0, 0, d['InputDiameter']/2], [d['Length'], 0, d['OutputDiameter']/2]])
    p.add('solid.cylinder', name='Pin hole', operation='cut', diameter='PinDiameter',
          base=['Length - OutputLength/3', 0, '-OutputDiameter'], height='2*OutputDiameter')
    p.finish('Stepped shaft', CHROME)
    return p


def couplings(build):
    group = 'motion/couplings'
    build(group, 'universal-joint', 'Single universal joint', universal_joint,
          [dict(InputBore=a, OutputBore=b, Outside=od, Length=2*od, PinDiameter=od/6, Clearance=.1)
           for a, b, od, _ in PAIRS],
          options=SEATS, source='Assembly', bodies=13,
          specs={'Straight length': 'Length', 'Yoke diameter': 'Outside', 'Trunnion diameter': 'PinDiameter',
                 'Diametral play': 'Clearance', 'Material': 'Steel'},
          seat={'Socket depth': lambda d: mm(d['Length']/2 - .43*d['Outside']), 'Set screws': '2 × M4',
                'Initial joint angle': '15°'},
          notes={'InputAngle': TURN,
                 'JointAngle': 'Output shaft tilt, limited to ±20 deg. Set to 0 deg for alignment.',
                 'Length': 'Distance between the socket ends with the shafts in line.',
                 'Clearance': 'Diametral running clearance between each trunnion and its cup.'},
          description='Two rotating forks share a cross with four trunnions. Each fork carries two closed bearing cups, split retaining rings and a slotted shaft screw.',
          application='Set JointAngle from −20° to +20° for the shaft bend. Turn InputAngle to rotate the input fork, rock the cross and follow the changing output speed.',
          principle='The pins pivot inside the cups while the snap rings restrain the cup ends. Hide a ring and cup to inspect the pin. Length measures the aligned assembly. The M4 locking threads use nominal cylinders.',
          keywords=['U-joint', 'U-joints', 'Cardan', 'Hooke joint', 'universal joints', 'cardan shaft',
                    'карданний шарнір', 'карданна передача', 'кардан', 'хрестовина'])
    build(group, 'jaw-coupling', 'Jaw coupling', jaw_coupling,
          [dict(InputBore=a, OutputBore=b, Outside=od, Length=length, SpiderWidth=od/3, Gap=.25)
           for a, b, od, length in PAIRS],
          options=SEATS, source='Assembly', bodies=3,
          specs={'Length': 'Length', 'Outside diameter': 'Outside', 'Spider width': 'SpiderWidth',
                 'Material': 'Aluminum / polyurethane'},
          seat={'Socket depth': lambda d: mm((d['Length']-d['SpiderWidth'])/2-d['Gap']),
                'End clearance': 'Gap', 'Set screws': '2 × M4'},
          notes={'InputAngle': TURN, 'SpiderWidth': 'Axial thickness of the insert between the two three-jaw hubs.',
                 'Gap': 'Axial clearance between each end of the insert and its adjacent hub.'},
          description='Two three-jaw hubs separated by a six-arm elastomer spider.',
          application='Turn InputAngle or play the One input turn motion study. Both shafts turn together. The insert is shown without elastic deformation.',
          principle='Each hub engages alternating gaps in the insert. The jaws compress the spider arms to transmit torque. Gap controls the end clearance on each side.',
          keywords=['flexible coupling', 'elastomer spider', 'jaw coupler', 'spider coupling',
                    'кулачкова муфта', 'пружна муфта', 'муфта із зірочкою'])


def clutches(build):
    group = 'motion/clutches'
    # The clutch and replacement ring share the same three lining dimensions.
    sizes = [(10, 12, 26, 50, 2), (6, 8, 18, 32, 1.5), (8, 8, 20, 40, 2),
             (12, 14, 30, 60, 2.5), (16, 20, 40, 80, 3), (20, 25, 50, 100, 4)]
    lining_dims = {'Lining OD': 'LiningOD', 'Lining ID': 'LiningID', 'Thickness': 'Thickness'}
    build(group, 'disc-clutch', 'Single-face disc clutch', disc_clutch,
          [dict(InputBore=a, OutputBore=b, LiningID=inside, LiningOD=od, Thickness=t,
                HubLength=od*.32, PlateThickness=od*.1, Gap=.5)
           for a, b, inside, od, t in sizes],
          options=SEATS, source='Assembly', bodies=3,
          specs={**lining_dims, 'Plate thickness': 'PlateThickness',
                 'Outside diameter': lambda d: mm(d['LiningOD']+2),
                 'Length': lambda d: mm(2*(d['HubLength'] + d['PlateThickness']) + d['Thickness'] + d['Gap'])},
          seat={'Socket depth': lambda d: mm(d['PlateThickness'] + d['HubLength']),
                'Face gap': 'Gap', 'Set screws': '2 × M4'},
          notes={'InputAngle': TURN, 'ReleasedAngle': 'Output shaft angle while the plates are separated.',
                 'Gap': 'Axial separation of the friction surfaces. Zero brings the faces into contact.',
                 'Thickness': 'Total lining thickness before relief grooves.'},
          description='Opposed steel hubs with an annular friction lining and an adjustable release gap.',
          application='Set Gap to 0 mm to rotate both hubs with InputAngle. With the faces separated, ReleasedAngle independently positions the output shaft.',
          principle='The lining sits against the input plate. The output plate moves along the axis as Gap changes. The actuator, preload hardware and set screws are separate.',
          keywords=['disc clutch', 'friction clutch', 'disk clutch', 'clutches', 'зчеплення',
                    'фрикційна муфта', 'дискова муфта'])
    build(group, 'friction-lining', 'Annular friction lining', friction_lining,
          [dict(LiningID=inside, LiningOD=od, Thickness=t) for _, _, inside, od, t in sizes],
          options=lining_dims, specs={'Material': 'Friction composite', 'Radial grooves': '8',
                                      'Groove depth': lambda d: mm(.3*d['Thickness'])},
          seat={'Contact band width': lambda d: mm((d['LiningOD']-d['LiningID'])/2)},
          description='A flat annular brake or clutch facing with eight shallow radial grooves.',
          application='Match the inner diameter, outer diameter and thickness to the clutch plate or brake layout. The flat rear face seats against the carrier.',
          principle='Thickness controls the full axial height. The radial grooves occupy the outer 30% of the thickness on the contact side.',
          keywords=['brake lining', 'clutch lining', 'brake pad', 'friction ring', 'friction disc',
                    'гальмівна накладка', 'фрикційна накладка', 'фрикційне кільце', 'накладка зчеплення'])


def hardware(build):
    group = 'motion/shaft-hardware'
    bores = [10, 6, 8, 12, 16, 20]
    build(group, 'two-piece-shaft-collar', 'Two-piece shaft collar', two_piece_collar,
          [dict(Bore=b, Outside=b+20, Width=12 if b <= 12 else 14, Gap=1) for b in bores],
          options={'Bore': 'Bore'}, bodies=2,
          specs={'Outside diameter': 'Outside', 'Width': 'Width', 'Clamping gap': 'Gap', 'Material': 'Steel'},
          seat={'Shaft diameter': 'Bore', 'Clamp screws': '2 × M4', 'Clearance': '4.5 mm',
                'Head recess': '7.8 mm', 'Bolt spacing': lambda d: mm((d['Bore']+d['Outside'])/2-1)},
          description='A split shaft stop with a removable cap and two recessed screw seats.',
          application='Fit a stop around a shaft without sliding the collar past an existing gear or bearing. Allow room above the cap for a hex key.',
          principle='The cap carries clearance holes. The base has two tapped holes for separate clamp screws. Gap sets the separation between the two flat faces.',
          keywords=['double split', 'two piece clamp', 'shaft collars', 'shaft stop', 'split shaft collar',
                    'затискне кільце', 'рознімне кільце', 'стопорна втулка'])
    build(group, 'flanged-shaft-collar', 'Flanged shaft collar', flanged_collar,
          [dict(Bore=b, Outside=b+12, Width=16 if b <= 12 else 20, FlangeDiameter=b+24, FlangeThickness=4)
           for b in bores],
          options={'Bore': 'Bore'},
          specs={'Barrel diameter': 'Outside', 'Width': 'Width', 'Flange diameter': 'FlangeDiameter',
                 'Flange thickness': 'FlangeThickness', 'Material': 'Steel'},
          seat={'Shaft diameter': 'Bore', 'Set screw': 'M4',
                'Barrel length': lambda d: mm(d['Width']-d['FlangeThickness'])},
          description='A steel locating collar with a broad shoulder and a radial tapped hole.',
          application='Provide an axial stop for a roller or bushing and check the space needed for the larger flange.',
          principle='A separate radial set screw locks the collar to the shaft. Width includes the flange thickness.',
          keywords=['shaft collars', 'flange stop', 'set screw collar', 'shoulder collar',
                    'фланцеве кільце', 'упорна втулка', 'стопорна втулка з фланцем'])
    build(group, 'parallel-key-stock', 'Parallel key stock', key_stock,
          [dict(Width=w, Height=h, Length=length)
           for w, h in [(4, 4), (2, 2), (3, 3), (5, 5), (6, 6), (8, 7)] for length in [50, 100]],
          options={'Width': 'Width', 'Height': 'Height', 'Length': 'Length'},
          specs={'Material': 'Steel', 'Edge break': lambda d: mm(min(d['Width'], d['Height'])/12)},
          seat={'Keyway width': 'Width'},
          description='Straight steel key stock with square ends and four chamfered longitudinal edges.',
          application='Choose the section to fit a shaft and hub keyway. Change Length to represent the cut piece.',
          principle='The stock runs along X. Width sets the distance across the working flanks and Height spans the shaft and hub slots.',
          keywords=['key stock', 'machine keys', 'square key', 'parallel key', 'rectangular key',
                    'призматична шпонка', 'шпонковий прокат', 'шпонка', 'шпонки'])
    build(group, 'stepped-shaft', 'Stepped rotary shaft', stepped_shaft,
          [dict(Diameter=od, Length=length, InputDiameter=a, OutputDiameter=b,
                InputLength=left, OutputLength=right, PinDiameter=pin)
           for od, length, a, b, left, right, pin in [(14, 80, 10, 8, 20, 22, 2), (10, 60, 8, 6, 15, 18, 1.5),
                                                      (12, 70, 8, 8, 18, 20, 2), (16, 100, 12, 10, 25, 28, 2.5),
                                                      (20, 120, 16, 12, 28, 32, 3), (25, 150, 20, 16, 35, 40, 4)]],
          options={'Diameter': 'Diameter', 'Length': 'Length',
                   'Input journal': 'InputDiameter', 'Output journal': 'OutputDiameter'},
          specs={'Material': 'Steel',
                 'Center span': lambda d: mm(d['Length']-d['InputLength']-d['OutputLength'])},
          seat={'Input length': 'InputLength', 'Output length': 'OutputLength',
                'Pin hole diameter': 'PinDiameter', 'Pin end offset': lambda d: mm(d['OutputLength']/3)},
          description='A turned steel shaft with two reduced journals, integral shoulders and a transverse pin hole.',
          application='Position bearings or hubs against the shoulders and check the available length for a cross pin at the output.',
          principle='Length includes both journals. The center span follows the two journal lengths. The pin center sits one third of OutputLength from the free end.',
          keywords=['rotary shafts', 'drive shaft', 'stepped axle', 'journal', 'поворотний вал',
                    'ступінчастий вал', 'ступінчасті вали', 'вісь', 'цапфа'])


def reducers(build):
    # Reference envelopes in mm. Both layouts have the same journals and key seats.
    rows = [
        (8, 14, 20, 28, 46, 62, 70, 6, 58, 5.5),
        (6, 10, 14, 20, 36, 46, 56, 5, 46, 4.5),
        (10, 16, 24, 32, 56, 70, 84, 8, 70, 6.6),
        (14, 22, 32, 45, 76, 90, 112, 9, 94, 8.5),
    ]
    inline, angled = [], []
    for a, b, left, right, width, length, flange, t, pitch, hole in rows:
        shafts = dict(InputDiameter=a, OutputDiameter=b, InputLength=left, OutputLength=right,
                      InputKeyWidth=KEYWAYS[a][0], InputKeyDepth=KEYWAYS[a][1],
                      OutputKeyWidth=KEYWAYS[b][0], OutputKeyDepth=KEYWAYS[b][1],
                      InputPilot=2*a, OutputPilot=2*b, PilotHeight=t, MountHole=hole)
        inline.append(dict(**shafts, Outside=width, Length=length, FlangeDiameter=flange,
                           FlangeThickness=t, BoltCircle=pitch))
        angled.append(dict(**shafts, Width=width, Height=width+t, FootWidth=flange,
                           BaseThickness=t, PitchX=width-2*t, PitchY=pitch))
    options = {'Input shaft': 'InputDiameter', 'Output shaft': 'OutputDiameter'}
    journals = {'Input extension': 'InputLength', 'Output extension': 'OutputLength',
                'Input key slot': lambda d: mm(d['InputKeyWidth']) + ' × ' + mm(d['InputKeyDepth']),
                'Output key slot': lambda d: mm(d['OutputKeyWidth']) + ' × ' + mm(d['OutputKeyDepth'])}
    seats = {'Mounting holes': lambda d: '4 × Ø' + mm(d['MountHole']), 'Input boss': 'InputPilot',
             'Output boss': 'OutputPilot', 'Boss height': 'PilotHeight'}
    notes = {'InputAngle': 'Turn the input shaft in degrees. The meshing gears and output follow automatically.',
             'FaceWidth': 'Axial contact width for spur gears or the face length along a bevel cone.',
             'InputLength': 'Exposed input shaft length measured from the input boss.',
             'OutputLength': 'Exposed output shaft length measured from the output boss.',
             'PilotHeight': 'Projection of each boss from the adjoining case face.'}
    build('motion/reducers', 'inline-speed-reducer', 'Inline speed reducer', inline_reducer,
          inline, options=options, bodies=7, notes=notes, source='Assembly',
          specs={**journals, 'Case diameter': 'Outside', 'Case length': 'Length',
                 'Ratio': '4:1', 'Sun teeth': '18', 'Planet teeth': '18', 'Ring teeth': '54', 'Planets': '3',
                 'Module': lambda d: mm(d['Outside']/62.5), 'Face width': lambda d: mm(8*d['Outside']/62.5),
                 'Tip to tip': lambda d: mm(d['Length']+2*d['PilotHeight']+d['InputLength']+d['OutputLength'])},
          seat={**seats, 'Flange diameter': 'FlangeDiameter', 'Flange thickness': 'FlangeThickness',
                'Bolt circle': 'BoltCircle', 'Planet pin circle': lambda d: mm(36*d['Outside']/62.5),
                'Carrier phase': '1.25°'},
          description='Open 4:1 planetary reducer with a fixed ring, three planets, a pinned carrier and keyed shafts.',
          application='Mount the motor on the rear flange. Play the One input turn motion study to see the planet gears and carrier move. Change InputAngle under Parameters to set the starting angle.',
          principle='The fixed 54-tooth ring and 18-tooth sun give one output revolution per four input revolutions. Each planet turns half a turn backwards per input turn. Outside sets the module. The frame has plain journal seats.',
          keywords=['speed reducers', 'coaxial gearbox', 'inline reducer', 'gearhead', 'редуктор',
                    'співвісний редуктор', 'планетарний редуктор', 'planetary reducer', 'редуктори'])
    build('motion/reducers', 'right-angle-reducer', 'Right-angle speed reducer', right_angle_reducer,
          angled, options=options, bodies=3, notes=notes, source='Assembly',
          specs={**journals, 'Case width': 'Width', 'Case height': 'Height',
                 'Ratio': '2:1', 'Input teeth': '16', 'Output teeth': '32',
                 'Module': lambda d: mm(d['Width']/44), 'Face width': lambda d: mm(d['Width']/11),
                 'Total height': lambda d: mm(d['Height']+d['PilotHeight']+d['OutputLength'])},
          seat={**seats, 'Foot width': 'FootWidth', 'Base thickness': 'BaseThickness',
                'Mounting pitch X': 'PitchX', 'Mounting pitch Y': 'PitchY',
                'Input axis height': lambda d: mm((d['Height']+d['BaseThickness'])/2)},
          description='Open 2:1 straight bevel reducer with keyed shafts, a bearing bridge and four mounting holes.',
          application='Use the foot holes to locate the frame and align the motor with the side register. Play the One input turn motion study to rotate the pinion and output wheel. Change InputAngle under Parameters to set the starting angle.',
          principle='A 16-tooth pinion on X meshes with a 32-tooth gear on Z. Every positive input revolution turns the output through minus 180 degrees. Width sets the tooth module. Height includes the base plate and excludes the output boss.',
          keywords=['speed reducers', '90 degree gearbox', 'right angle gearhead', 'редуктор',
                    'кутовий редуктор', 'редуктори'])


if __name__ == '__main__':
    selected = set(sys.argv[1:])

    def generate(group, slug, *args, **kwargs):
        if not selected or slug in selected:
            build(group, slug, *args, **kwargs)
            if slug == 'universal-joint':
                verify_universal_joint()
            if slug == 'inline-speed-reducer':
                seat_planets()
            if group == 'motion/reducers':
                verify_reducer(slug)

    for generate_series in (couplings, clutches, hardware, reducers):
        generate_series(generate)

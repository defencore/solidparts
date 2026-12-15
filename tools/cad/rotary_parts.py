"""Build editable rotating hardware with the native SolidCraft CLI."""
import math
import sys

from component import build
from couplings import lock
from hardware import mm
from motion import BLACK, CHROME, STEEL, Part
from shafts import KEYWAYS
from special_bearings import polymer

HUBS = ['Input hub', 'Output hub']
SEATS = {'Input bore': 'InputBore', 'Output bore': 'OutputBore'}
# Input shaft, output shaft, outer diameter and length of the coupling in mm.
PAIRS = [(8, 10, 30, 42), (5, 6, 20, 30), (6, 8, 24, 36), (10, 10, 30, 42),
         (12, 14, 38, 52), (16, 20, 52, 68)]


def hub(p, end, base, diameter, length, screw, plate=None):
    body = end + ' hub'
    p.cylinder(end + ' socket', diameter, length, base, body_name=body)
    if plate is not None:
        p.cylinder(end + ' plate', 'Outside', 'PlateThickness', plate, 'join', targets=[body])
    p.cylinder(end + ' seat', end + 'Bore', length + ' + 2 mm', f'({base}) - 1 mm',
               'cut', targets=[body])
    lock(p, end + ' lock', diameter + '/2', screw)
    return body


def universal_joint(d):
    # Both yokes locate on the same origin. Only the driven yoke pivots around Y.
    p = Part(**d, Offset='Outside * 0.43', Socket='Length / 2 - Offset',
             EarWidth='Outside * 0.38', EarWall='Outside * 0.15', ForkGap='Outside * 0.58',
             CrossSpan='ForkGap + 1.90 * EarWall')
    p.add('parameters.add', name='JointAngle', unit='deg', expression='15 deg', favorite=True)
    for i, (end, base, bottom) in enumerate([('Input', '-Length/2', '-Offset'),
                                             ('Output', 'Offset', 0)]):
        body = hub(p, end, base, 'Outside', 'Socket', base + ' + Socket/2')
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
              diameter='PinDiameter + Clearance', operation='cut', targets=[body])
    p.cylinder('Cross center', 'Outside * 0.38', 'Outside * 0.25', '-Outside/8', body_name='Cross')
    for i, axis in enumerate('XY'):
        origin = [0, 0, 0]
        origin[i] = '-CrossSpan/2'
        p.add('solid.cylinder', name=axis + ' trunnions', axis=axis, base=origin, height='CrossSpan',
              diameter='PinDiameter', operation='join', targets=['Cross'])
    p.add('solid.move', name='Articulation', bodies=['Output hub'], axis=[0, 1, 0], angle='JointAngle')
    p.finish(HUBS, STEEL)
    p.finish('Cross', '#b88945')
    return p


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
    for end, base, z, angle in [('Input', '0 mm', 'Socket', 0),
                                ('Output', 'Length-Socket', 'Socket+Gap', 60)]:
        body = hub(p, end, base, 'Outside', 'Socket', base + ' + Socket/2')
        sector(p, body, end + ' jaw', angle, 15, .31, z, 'JawLength', 3)
    p.cylinder('Spider core', 'Outside * 0.56', 'SpiderWidth', 'Socket+Gap', body_name='Spider')
    p.cylinder('Spider opening', 'Outside * 0.32', 'SpiderWidth+2 mm', 'Socket+Gap-1 mm',
               'cut', targets=['Spider'])
    sector(p, 'Spider', 'Spider arm', 30, 14.5, .25, 'Socket+Gap', 'SpiderWidth', 6)
    p.finish(HUBS, STEEL, material='Aluminum')
    polymer(p, ['Spider'], 'Polyurethane insert', '#d95a26', 1.2)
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
             Outside='LiningOD + 2 mm', OutputFace='SeatDepth + Thickness + Gap',
             Length='OutputFace + SeatDepth')
    for end, face, z in [('Input', 'HubLength', '0 mm'), ('Output', 'OutputFace', 'OutputFace')]:
        screw = 'HubLength/2' if end == 'Input' else 'Length - HubLength/2'
        hub(p, end, z, 'HubDiameter', 'SeatDepth', screw, plate=face)
    lining(p, 'SeatDepth')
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
          options=SEATS, source='Assembly', bodies=3,
          specs={'Straight length': 'Length', 'Yoke diameter': 'Outside', 'Trunnion diameter': 'PinDiameter',
                 'Diametral play': 'Clearance', 'Material': 'Steel'},
          seat={'Socket depth': lambda d: mm(d['Length']/2 - .43*d['Outside']), 'Set screws': '2 × M4',
                'Initial joint angle': '15°'},
          notes={'JointAngle': 'Angle of the output shaft about the center of the cross. Set to 0 deg for alignment.',
                 'Length': 'Distance between the socket ends with the shafts in line.',
                 'Clearance': 'Added to each trunnion diameter to form the pivot bore.'},
          description='Two steel forks joined by a cross with perpendicular trunnions and separate shaft seats.',
          application='Check clearance between a motor and a driven shaft that meet at an angle. Set JointAngle in degrees to swing the output fork about the cross.',
          principle='The two forks pivot about perpendicular pins. Length measures the aligned assembly. The layout omits bearing caps, pin retainers and set screws.',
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
          notes={'SpiderWidth': 'Axial thickness of the insert between the two three-jaw hubs.',
                 'Gap': 'Axial clearance between each end of the insert and its adjacent hub.'},
          description='Two three-jaw hubs separated by a six-arm elastomer spider.',
          application='Connect a motor to a driven shaft with an elastic element between the hubs. Keep both shaft ends clear of the insert.',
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
          notes={'Gap': 'Axial separation of the friction surfaces. Zero brings the faces into contact.',
                 'Thickness': 'Total lining thickness before relief grooves.'},
          description='Opposed steel hubs with an annular friction lining and an adjustable release gap.',
          application='Reserve space for a disengaging shaft connection. Set Gap to 0 mm for face contact or increase it to show the axial release travel.',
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


def reducer_shafts(p, angled):
    """Locate the keyed extensions from their respective mounting faces."""
    for end in ['Input', 'Output']:
        horizontal = angled and end == 'Input'
        shaft = end + ' shaft'
        diameter, length = end + 'Diameter', end + 'Length'
        slot, depth = end + 'KeyWidth', end + 'KeyDepth'
        if horizontal:
            axis, pilot = 'X', ['Width/2', 0, 'AxisHeight']
            face = 'Width/2 + PilotHeight'
            base = [face, 0, 'AxisHeight']
            corner = [face, '-InputKeyWidth/2', 'AxisHeight + InputDiameter/2 - InputKeyDepth']
            extent = ['InputLength + 1 mm', slot, depth+' + 1 mm']
        else:
            axis = 'Z'
            if end == 'Input':
                plane, face = '-PilotHeight', '-PilotHeight - InputLength'
            else:
                plane = 'Height' if angled else 'Length'
                face = plane + ' + PilotHeight'
            pilot, base = [0, 0, plane], [0, 0, face]
            corner = ['-'+slot+'/2', diameter+'/2 - '+depth, face]
            extent = [slot, depth+' + 1 mm', length]
        p.add('solid.cylinder', name=end + ' boss', operation='join', targets=['Case'],
              axis=axis, base=pilot, diameter=end + 'Pilot', height='PilotHeight')
        p.add('solid.cylinder', name=shaft, body_name=shaft, axis=axis, base=base,
              diameter=diameter, height=length)
        p.add('solid.box', name=end + ' keyway', operation='cut', targets=[shaft],
              corner=corner, length=extent[0], width=extent[1], height=extent[2])
    p.finish('Case', '#477591', material='Aluminum')
    p.finish(['Input shaft', 'Output shaft'], CHROME)
    return p


def inline_reducer(d):
    p = Part(**d, Cover='Length / 9')
    p.cylinder('Rear cover', 'Outside', 'Cover', body_name='Case')
    p.cylinder('Housing barrel', 'Outside * 0.96', 'Length - Cover - FlangeThickness', 'Cover', 'join')
    p.cylinder('Mounting flange', 'FlangeDiameter', 'FlangeThickness', 'Length - FlangeThickness', 'join')
    p.add('solid.cylinder', name='Flange hole', operation='cut', diameter='MountHole',
          base=['BoltCircle/2', 0, 'Length - FlangeThickness - 1 mm'], height='FlangeThickness + 2 mm')
    p.add('solid.pattern.circular', name='Four flange holes', features=['Flange hole'], axis='Z', count=4)
    return reducer_shafts(p, False)


def right_angle_reducer(d):
    p = Part(**d, AxisHeight='(Height + BaseThickness)/2')
    p.add('solid.box', name='Case blank', body_name='Case', length='Width', width='Width',
          height='Height - BaseThickness', corner=['-Width/2', '-Width/2', 'BaseThickness'])
    r = d['Width']/2
    p.add('solid.chamfer', name='Corner reliefs', distance='Width*0.08',
          edges=[[x, y, d['Height']/2] for x in (-r, r) for y in (-r, r)])
    p.add('solid.box', name='Foot plate', operation='join', length='Width', width='FootWidth',
          height='BaseThickness', corner=['-Width/2', '-FootWidth/2', 0])
    p.add('solid.cylinder', name='Foot hole', operation='cut', diameter='MountHole',
          base=['-PitchX/2', '-PitchY/2', -1], height='BaseThickness + 2 mm')
    p.add('solid.pattern.rectangular', name='Four foot holes', features=['Foot hole'],
          dir1=[1, 0, 0], count1=2, spacing1='PitchX', dir2=[0, 1, 0], count2=2, spacing2='PitchY')
    return reducer_shafts(p, True)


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
    notes = {'InputLength': 'Exposed input shaft length measured from the input boss.',
             'OutputLength': 'Exposed output shaft length measured from the output boss.',
             'PilotHeight': 'Projection of each boss from the adjoining case face.'}
    build('motion/reducers', 'inline-speed-reducer', 'Inline speed reducer', inline_reducer,
          inline, options=options, bodies=3, notes=notes,
          specs={**journals, 'Case diameter': 'Outside', 'Case length': 'Length',
                 'Tip to tip': lambda d: mm(d['Length']+2*d['PilotHeight']+d['InputLength']+d['OutputLength'])},
          seat={**seats, 'Flange diameter': 'FlangeDiameter', 'Flange thickness': 'FlangeThickness',
                'Bolt circle': 'BoltCircle'},
          description='Mounting envelope of a coaxial gearbox with a four-hole flange and two keyed shaft extensions.',
          application='Position a reducer between a motor and an aligned driven shaft. Match the output boss to the locating recess and check the bolt circle.',
          principle='Length spans the case including its flange. Each extension starts at the end of its boss. The model covers external interfaces only and omits the gear train.',
          keywords=['speed reducers', 'coaxial gearbox', 'inline reducer', 'gearhead', 'редуктор',
                    'співвісний редуктор', 'редуктори'])
    build('motion/reducers', 'right-angle-reducer', 'Right-angle speed reducer', right_angle_reducer,
          angled, options=options, bodies=3, notes=notes,
          specs={**journals, 'Case width': 'Width', 'Case height': 'Height',
                 'Total height': lambda d: mm(d['Height']+d['PilotHeight']+d['OutputLength'])},
          seat={**seats, 'Foot width': 'FootWidth', 'Base thickness': 'BaseThickness',
                'Mounting pitch X': 'PitchX', 'Mounting pitch Y': 'PitchY',
                'Input axis height': lambda d: mm((d['Height']+d['BaseThickness'])/2)},
          description='Foot-mounted gearbox envelope with a horizontal input and a vertical output shaft.',
          application='Check the input center height, output reach and four mounting holes in a right-angle drive.',
          principle='The keyed shafts lie on intersecting axes. Height includes the base plate and excludes the output boss. The internal transmission is omitted.',
          keywords=['speed reducers', '90 degree gearbox', 'right angle gearhead', 'редуктор',
                    'кутовий редуктор', 'редуктори'])


if __name__ == '__main__':
    selected = set(sys.argv[1:])

    def generate(group, slug, *args, **kwargs):
        if not selected or slug in selected:
            build(group, slug, *args, **kwargs)

    for generate_series in (couplings, clutches, hardware, reducers):
        generate_series(generate)

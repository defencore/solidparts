"""Standalone belt and chain components. Run drive_parts.py [chain-connecting-link]."""
import argparse
from math import pi, radians, sin, tan

from belt_drives import BELT, belt_path
from component import build
from hardware import mm, obround_profile
from motion import ROOT, Part, STEEL, run
from special_bearings import polymer


# Each fitted loop uses two equal pitch diameters. Pitch diameter, belt
# width, thickness, center distance and the matching pulley bore in mm.
VEE = [(50, 10, 6, 125, 12), (40, 8, 5, 90, 8), (60, 10, 6, 150, 12),
       (75, 13, 6, 175, 16), (100, 17, 11, 225, 20)]
FLAT = [(50, 12, 2.4, 125, 12), (32, 8, 1.6, 80, 8), (40, 10, 2, 100, 10),
        (75, 18, 2.4, 175, 16), (100, 25, 3, 225, 20)]
ROUND = [(32, 4, 8), (20, 2, 5), (25, 3, 6), (40, 5, 10), (50, 6, 12)]
PITCHES = [12.7, 6.35, 9.525, 15.875, 19.05]


def polygon(p, name, points, plane='XY'):
    p.add('sketch.create', name=name, plane=plane)
    p.add('sketch.line', closed=True, infer=False, points=points)
    p.add('sketch.finish')


def windows(p, center, diameter, height):
    p.add('solid.cylinder', name='Web opening', diameter=diameter, operation='cut',
          base=[center, 0, '-1 mm'], height=f'{height} + 2 mm')
    p.add('solid.pattern.circular', name='Lightening holes', features=['Web opening'], axis='Z', count=6)


def pulley(d):
    cord = 'CordDiameter' in d
    vee = 'BeltHeight' in d
    p = Part(**d, FaceWidth=('CordDiameter' if cord else 'BeltWidth') + ' + 4 mm',
             HubDiameter='Bore + 9 mm', Height='FaceWidth + 4 mm')
    if vee:
        # Right-hand axial outline of the pulley including a 1 mm projection
        # above the lip and 1 mm radial clearance underneath the belt.
        p.add('parameters.add', name='Rim', expression='PitchDiameter/2 + BeltHeight/3 - 1 mm')
        p.add('parameters.add', name='FloorRadius', expression='Rim - BeltHeight')
        p.add('parameters.add', name='HalfMouth', expression='BeltWidth/2 - 1 mm*tan(20 deg) + 0.04 mm')
        p.add('parameters.add', name='HalfRoot', expression='HalfMouth - BeltHeight*tan(20 deg)')
        polygon(p, 'Groove profile', [
            [0, 0], ['Rim', 0], ['Rim', '-FaceWidth/2 + HalfMouth'],
            ['FloorRadius', '-FaceWidth/2 + HalfRoot'], ['FloorRadius', '-FaceWidth/2 - HalfRoot'],
            ['Rim', '-FaceWidth/2 - HalfMouth'], ['Rim', '-FaceWidth'], [0, '-FaceWidth']], 'XZ')
        p.add('solid.revolve', name='Turn V track', axis='Z', operation='new', body_name='Pulley')
    else:
        outside = 'PitchDiameter' if cord else 'PitchDiameter - BeltThickness - 0.08 mm'
        p.cylinder('Running surface', outside, 'FaceWidth', body_name='Pulley')
        if cord:
            p.add('solid.torus', name='Cord track', operation='cut', center=[0, 0, 'FaceWidth/2'],
                  major='PitchDiameter/2', minor='CordDiameter/2 + 0.1 mm')
        p.add('parameters.add', name='FloorRadius', expression='PitchDiameter/2 - CordDiameter/2 - 0.1 mm'
              if cord else 'PitchDiameter/2 - BeltThickness/2 - 0.04 mm')
    p.cylinder('Projecting hub', 'HubDiameter', '4 mm', 'FaceWidth', 'join')
    p.bore('Height')
    windows(p, 'HubDiameter/4 + FloorRadius/2', '(FloorRadius - HubDiameter/2)*0.52', 'Height')
    p.finish('Pulley', STEEL)
    return p


def belt(d):
    vee = 'BeltHeight' in d
    p = Part(**d, Rin='PitchDiameter/2', Rout='Rin',
             Thickness='BeltHeight' if vee else 'BeltThickness',
             OuterDepth='Thickness/3' if vee else 'Thickness/2', InnerDepth='Thickness - OuterDepth',
             PitchLength='2*CenterDistance + pi*PitchDiameter')
    for name, value in [('SinAlpha', '0'), ('CosAlpha', '1')]:
        p.add('parameters.add', name=name, unit='', expression=value)
    belt_path(p, vee)
    polymer(p, ['Belt'], 'Belt elastomer', BELT, 1.2)
    return p


def round_belt(d):
    p = Part(**d, Bend='PitchDiameter/2', PitchLength='2*CenterDistance + pi*PitchDiameter')
    p.add('sketch.create', plane='XY', name='Cord path')
    p.add('sketch.arc.center_point', center='origin', start=['-Bend', 0], end=[0, '-Bend'])
    p.add('sketch.line', points=['a1.end', ['CenterDistance', '-Bend']], infer=False)
    p.add('sketch.arc.center_point', center=['CenterDistance', 0], start='l1.end', end=['CenterDistance', 'Bend'])
    p.add('sketch.line', points=['a2.end', [0, 'Bend']], infer=False)
    p.add('sketch.arc.center_point', center='origin', start='l2.end', end='a1.start')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('sketch.create', plane='XZ', name='Cord section')
    p.add('sketch.circle.center', center=['-Bend', 0], diameter='CordDiameter')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.sweep', sketch='Cord section', path_sketch='Cord path', path=['a1','l1','a2','l2','a3'],
          operation='new', body_name='Belt', name='Round drive belt')
    p.add('browser.visibility', items=['Cord path', 'Cord section'], visible=False)
    polymer(p, ['Belt'], 'Polyurethane', '#2d907b', 1.2)
    return p


def deflection_gauge(d):
    p = Part(**d, StandOff='2.5*ProbeDiameter', BeamTop='StandOff + ProbeDiameter',
             Reading='max(0 mm, min(Deflection, ScaleLength))', ProbeZ='ProbeDiameter/2 - Reading',
             CapZ='BeamTop + ScaleLength + ProbeDiameter - Reading')
    p.add('solid.box', name='Bridge', length='Span + ProbeDiameter', width='ContactWidth',
          height='ProbeDiameter', corner=['-(Span + ProbeDiameter)/2', '-ContactWidth/2', 'StandOff'],
          body_name='Bridge')
    for side, x in [('Left', '-Span/2'), ('Right', 'Span/2')]:
        p.add('solid.box', name=side + ' support', operation='join', length='ProbeDiameter', width='ContactWidth',
              height='StandOff - ProbeDiameter/2', corner=[x+'-ProbeDiameter/2', '-ContactWidth/2', 'ProbeDiameter/2'])
        p.add('solid.cylinder', name=side + ' contact', operation='join', diameter='ProbeDiameter',
              height='ContactWidth', base=[x, '-ContactWidth/2', 'ProbeDiameter/2'], axis='Y')
    p.bore('BeamTop', 'ProbeDiameter + 0.2 mm')
    p.finish('Bridge', STEEL, material='Aluminum')
    p.cylinder('Sliding pin', 'ProbeDiameter', 'CapZ - ProbeZ', 'ProbeZ', body_name='Probe')
    p.add('solid.cylinder', name='Probe contact', operation='join', targets=['Probe'], diameter='ProbeDiameter',
          height='ContactWidth', base=[0, '-ContactWidth/2', 'ProbeZ'], axis='Y')
    p.cylinder('Thumb pad', 'ProbeDiameter*2.4', 'ProbeDiameter/2', 'CapZ', 'join', targets=['Probe'])
    for n in range(6):
        p.add('solid.torus', name=f'Scale ring {n}', major='ProbeDiameter/2', minor='.12 mm',
              center=[0, 0, f'BeamTop + ScaleLength*{n}/5 - Reading'], operation='cut', targets=['Probe'])
    p.finish('Probe', '#b16f25', material='Brass')
    return p


def belt_gauge(d):
    p = Part(**d, RootWidth='BeltWidth - 2 * BeltHeight * tan(20 deg)', End='BeltWidth*1.5')
    polygon(p, 'Profile template', [
        ['-End', '-2*BeltHeight'], ['End', '-2*BeltHeight'], ['End', 0],
        ['BeltWidth/2', 0], ['RootWidth/2', '-BeltHeight'], ['-RootWidth/2', '-BeltHeight'],
        ['-BeltWidth/2', 0], ['-End', 0]])
    p.add('solid.extrude', name='Cut plate', distance='Thickness', body_name='Section gauge')
    p.add('solid.cylinder', name='Hanging eye', operation='cut', diameter='BeltHeight*0.6',
          height='Thickness+2 mm', base=['-BeltWidth', '-BeltHeight', -1])
    p.finish('Section gauge', '#ce9d48', material='Brass')
    return p


def sprocket(d):
    p = Part()
    p.add('parameters.add', name='Teeth', unit='', expression=str(d['Teeth']), favorite=True)
    for key, expr in d.items():
        if key != 'Teeth':
            p.add('parameters.add', name=key, expression=mm(expr), favorite=True)
    for name, expr in [('PitchRadius', 'Pitch/(2*sin(180 deg/Teeth))'),
                       ('HubDiameter', 'Bore + 0.62*Pitch'), ('HubWidth', '0.94*Pitch')]:
        p.add('parameters.add', name=name, expression=expr)
    p.cylinder('Tooth blank', '2*PitchRadius + 0.44*Pitch', 'ToothWidth', body_name='Sprocket')
    # Radial relief at the mouth, matching the catalog single-strand drive.
    p.add('solid.cylinder', name='Roller seat', operation='cut',
          base=['PitchRadius + 0.12*Pitch', 0, -1], height='ToothWidth + 2 mm',
          diameter='RollerDiameter + 0.30*Pitch')
    p.add('solid.pattern.circular', name='Tooth spaces', axis='Z', features=['Roller seat'], count='Teeth')
    p.cylinder('Shaft hub', 'HubDiameter', 'HubWidth - ToothWidth', 'ToothWidth', 'join')
    p.bore('HubWidth')
    windows(p, 'PitchRadius/2 + Bore/4', '(PitchRadius - Bore/2 - 0.75*Pitch)*0.54', 'HubWidth')
    p.finish('Sprocket', STEEL)
    return p


def obround(p, name, first, last, width, start, thickness, **kwargs):
    p.steps.extend(obround_profile(name + ' plan', first, last, width))
    p.add('solid.extrude', name=name, start_offset=start, distance=thickness, **kwargs)


def link(d):
    p = Part(**d, Eye='Pitch*0.8', PinLength='InsideGap + 2*PlateThickness + 0.12*Pitch',
             ClipThickness='Pitch*0.036', ClipCenter='PinLength-0.055*Pitch',
             SeatDiameter='PinDiameter-0.039*Pitch', SpringGap='SeatDiameter-0.05*Pitch')
    for name, z in [('Pin plate', 0), ('Cover', 'InsideGap + PlateThickness')]:
        obround(p, name, 0, 'Pitch', 'Eye', z, 'PlateThickness', body_name=name)
    for index, x in enumerate([0, 'Pitch'], 1):
        p.add('solid.cylinder', name=f'Clearance {index}', operation='cut', targets=['Cover'],
              diameter='PinDiameter + 0.01*Pitch', height='PinLength', base=[x, 0, 0])
        p.add('solid.cylinder', name=f'Pin {index}', operation='join', targets=['Pin plate'],
              diameter='PinDiameter', height='PinLength', base=[x, 0, 0])
        p.add('solid.torus', name=f'Clip groove {index}', operation='cut', targets=['Pin plate'],
              major='PinDiameter/2', minor='Pitch*0.03', center=[x, 0, 'ClipCenter'])
    # Both seats fit inside the toroidal grooves at each face of the clip.
    # A narrower opening between seats forms the two spring arms.
    obround(p, 'Clip blank', 0, 'Pitch', '(PinDiameter+0.16*Pitch)',
            'ClipCenter-ClipThickness/2', 'ClipThickness', body_name='Spring clip')
    for index,x in enumerate([0,'Pitch'],1):
        p.add('solid.cylinder', name=f'Clip seat {index}', operation='cut', targets=['Spring clip'],
              diameter='SeatDiameter', height='Pitch', base=[x,0,'ClipCenter-Pitch/2'])
    p.add('solid.box', name='Clip fork', operation='cut', targets=['Spring clip'],
          corner=[0,'-SpringGap/2','ClipCenter-Pitch/2'], length='Pitch*1.5',
          width='SpringGap', height='Pitch')
    p.finish('Spring clip','#363f4c')
    p.finish('Cover', '#7b8999')
    p.finish('Pin plate', STEEL)
    return p


def tensioner(d):
    p = Part(**d, AxleDiameter='RollerDiameter*0.3', PlateWidth='SlotWidth*3',
             PlateThickness='SlotWidth*0.65', Near='RollerDiameter/2 + SlotWidth',
             Far='Near + Travel')
    obround(p, 'Sliding arm', 0, 'Far', 'PlateWidth', 0, 'PlateThickness',
            body_name='Arm')
    obround(p, 'Adjusting slot', 'Near', 'Far',
            'SlotWidth', -1, 'PlateThickness + 2 mm', operation='cut', targets=['Arm'])
    p.cylinder('Shoulder pin', 'AxleDiameter', 'RollerWidth + 0.4 mm', 'PlateThickness', 'join')
    p.cylinder('Pin head', 'AxleDiameter*1.6', 'AxleDiameter*0.3', 'PlateThickness + RollerWidth + 0.4 mm', 'join')
    p.finish('Arm', STEEL)
    p.cylinder('Idler', 'RollerDiameter', 'RollerWidth', 'PlateThickness + 0.2 mm', body_name='Roller')
    p.cylinder('Running clearance', 'AxleDiameter + 0.2 mm', 'RollerWidth + 2 mm',
               'PlateThickness - 1 mm', 'cut', targets=['Roller'])
    polymer(p, ['Roller'], 'Acetal', '#3a627d', 1.41)
    return p


def chain_gauge(d):
    p = Part(**d, Span='8*Pitch + ExtraLength', HalfWidth='Pitch*0.75')
    # The bridge clears the intermediate rollers. Two half-circle seats on
    # its measuring edge compare the axes of the first and ninth rollers.
    p.add('solid.box', name='Gauge strip', length='Span + 1.1*Pitch', width='HalfWidth*2',
          height='Thickness', corner=['-0.55*Pitch', 0, 0], body_name='Pitch gauge')
    p.add('solid.box', name='Clear intermediate rollers', operation='cut', height='Thickness + 2 mm',
          length='Span - Pitch', width='Pitch/2 + 1 mm', corner=['Pitch/2', -1, -1])
    for name, x in [('Datum', 0), ('Comparison', 'Span')]:
        p.add('solid.cylinder', name=name+' seat', diameter='RollerDiameter + 0.05 mm',
              operation='cut', height='Thickness + 2 mm', base=[x, 0, -1])
    p.add('solid.cylinder', name='Hanging eye', diameter='Pitch*0.4', height='Thickness + 2 mm',
          operation='cut', base=[0, 'Pitch', -1])
    p.finish('Pitch gauge', STEEL)
    return p


def verify_plates(slug):
    """Check the plate and slot radii against their own active dimensions."""
    link = slug == 'chain-connecting-link'
    for path in (ROOT / 'chain-components' / slug).rglob('*.sc'):
        p = Part()
        p.add('config.table')
        p.add('inspect.interference')
        for name in (['Pin plate', 'Cover'] if link else ['Arm']):
            p.add('model.faces', body=name)
        table, _, *reports = run(p.steps, '--in', path)
        active = next(r for r in table['rows'] if r['name'] == table['active'])
        d = {k.removeprefix('param:'):float(v.split()[0]) for k,v in active['values'].items()}
        for report in reports:
            def centers(radius):
                return sorted({round(c['origin'][0], 4) for f in report['faces']
                               if (c := f.get('cylinder')) and abs(c['radius']-radius) < .0001})
            if link:
                assert centers(.4*d['Pitch']) == [0, d['Pitch']], path
            else:
                w = d['SlotWidth']
                near = d['RollerDiameter']/2 + w
                far = near + d['Travel']
                assert centers(.5*w) == [near, far] and centers(1.5*w) == [0, far], path


def belts():
    for sizes, slug, name, desc, usage, terms in [
        (VEE, 'v-groove-pulley', 'V-groove pulley',
         'Single 40° belt groove with a projecting hub and six web holes.',
         'Size the sheave by pitch diameter and the top width and height of its V-belt.',
         ['v pulley', 'vee sheave', 'шків клинопасовий', 'шків для клинового ременя']),
        (FLAT, 'flat-belt-pulley', 'Flat belt pulley',
         'Straight running face on a lightened pulley with a projecting hub.',
         'Use with a flat belt on parallel shafts. Check lateral tracking independently.',
         ['flat pulley', 'плоский шків', 'шків для плоского ременя']),
        (ROUND, 'round-belt-pulley', 'Round belt pulley',
         'A semicircular track guides a round drive cord around a bored pulley.',
         'Match the groove to the cord diameter and use the pitch diameter at the cord centerline.',
         ['cord pulley', 'round sheave', 'шків для круглого ременя', 'канавка під шнур'])
    ]:
        if sizes is ROUND:
            rows = [dict(PitchDiameter=dia, CordDiameter=cord, Bore=bore) for dia, cord, bore in sizes]
            profile = {'Cord diameter': 'CordDiameter'}
            specs = {'Track radius': lambda d: mm(d['CordDiameter']/2+.1)}
            principle = 'The circular groove radius exceeds half the cord diameter by 0.1 mm.'
        else:
            key = 'BeltHeight' if sizes is VEE else 'BeltThickness'
            profile = {'Belt width': 'BeltWidth', 'Belt height' if sizes is VEE else 'Belt thickness': key}
            rows = [dict(PitchDiameter=a, BeltWidth=b, **{key: c}, Bore=e) for a, b, c, _, e in sizes]
            if sizes is VEE:
                specs = {'Groove angle': '40°', 'Groove depth': key,
                         'Rim diameter': lambda d: mm(d['PitchDiameter'] + 2*d[key]/3 - 2)}
                principle = 'The belt projects 1 mm above the rim with 1 mm of clearance beneath the belt.'
            else:
                specs = {'Running diameter': lambda d: mm(d['PitchDiameter'] - d[key] - .08)}
                principle = 'The belt pitch line lies halfway through its thickness with 0.04 mm radial layout clearance.'
        build('motion/pulleys', slug, name, pulley, rows, family='pulley',
              description=desc, application=usage, principle=principle, keywords=terms,
              options={'Pitch diameter': 'PitchDiameter', **profile, 'Bore': 'Bore'},
              specs={**specs, 'Material': 'Steel', 'Face width': lambda d: mm(d.get('CordDiameter', d.get('BeltWidth'))+4)},
              seat={'Shaft diameter': 'Bore', 'Hub diameter': lambda d: mm(d['Bore']+9), 'Hub extension': '4 mm'},
              notes={'Bore': 'Shaft fit. Keep the hub and web openings clear of the belt track.'})
        if sizes is ROUND:
            continue
        rows = [dict(PitchDiameter=a, BeltWidth=b, **{key: c}, CenterDistance=l) for a, b, c, l, _ in sizes]
        build('motion/belts', 'v-belt' if sizes is VEE else 'flat-belt',
              'V-belt' if sizes is VEE else 'Flat drive belt', belt, rows, family='belt-component',
              options={**profile, 'Pitch diameter': 'PitchDiameter', 'Center distance': 'CenterDistance'},
              specs={'Pitch length': lambda d: mm(2*d['CenterDistance'] + pi*d['PitchDiameter']),
                     'Material': 'Elastomer', 'Section': '40° trapezoid' if sizes is VEE else 'Rectangular'},
              seat={'Pulley pitch diameter': 'PitchDiameter', 'Pulley spacing': 'CenterDistance'},
              description=('A continuous 40° V-belt' if sizes is VEE else 'A continuous flat belt') +
                          ' in its fitted position around two equal pulleys.',
              application='Set the pitch diameter and shaft spacing to check the envelope and required loop length.',
              principle='Two straight spans join two half circles. The model uses nominal geometry without stretch.',
              keywords=['drive belt', 'endless belt', 'приводний ремінь', 'пас'] +
                       (['клиновий ремінь', 'клиновий пас'] if sizes is VEE else ['плоский ремінь', 'плоский пас']),
              notes={'CenterDistance': 'Distance between pulley axes. Keep larger than the pulley diameter.'})
    build('motion/belts', 'belt-profile-gauge', 'V-belt profile gauge', belt_gauge,
          [dict(BeltWidth=w, BeltHeight=h, Thickness=2) for w, h in [(10, 6), (8, 5), (13, 6), (17, 11)]],
          family='belt-component', source='Custom',
          options={'Belt width': 'BeltWidth', 'Belt height': 'BeltHeight'},
          specs={'Included angle': '40°', 'Plate thickness': 'Thickness', 'Material': 'Brass'},
          seat={'Root width': lambda d: mm(d['BeltWidth'] - 2*d['BeltHeight']*tan(radians(20)))},
          description='A slotted inspection plate for comparing a V-belt section with a nominal profile.',
          application='Place the narrow face of a loose belt into the notch. Compare the sides and top at the lip.',
          principle='The cutout follows the 40° section to full depth. It checks shape only and does not measure tension.',
          keywords=['belt gauge', 'belt profile template', 'калібр ременя', 'шаблон клинового паса'])


def cord_and_gauge():
    build('motion/belts', 'round-belt', 'Round drive belt', round_belt,
          [dict(CordDiameter=c, PitchDiameter=a, CenterDistance=a*3) for a, c, _ in ROUND],
          family='belt-component',
          options={'Cord diameter': 'CordDiameter', 'Pitch diameter': 'PitchDiameter', 'Center distance': 'CenterDistance'},
          specs={'Pitch length': lambda d: mm(2*d['CenterDistance'] + pi*d['PitchDiameter']), 'Material': 'Polyurethane'},
          seat={'Track radius': lambda d: mm(d['CordDiameter']/2+.1)},
          description='Round polyurethane cord formed into an endless belt for two equal grooved pulleys.',
          application='Check the cord section against the groove and set the shaft spacing on the straight run.',
          principle='The centerline follows two semicircles and two straight tangents. The fitted length excludes stretch.',
          keywords=['cord belt', 'round drive belt', 'круглий ремінь', 'круглий пас', 'приводний шнур'])
    build('motion/belts', 'belt-deflection-gauge', 'Belt deflection gauge', deflection_gauge,
          [dict(Span=a, ContactWidth=b, ProbeDiameter=c, ScaleLength=s, Deflection=s*.4)
           for a, b, c, s in [(100, 14, 6, 10), (60, 10, 4, 5), (80, 12, 5, 5), (150, 20, 8, 15), (200, 25, 10, 20)]],
          family='belt-component', source='Assembly', bodies=2,
          options={'Contact span': 'Span', 'Contact width': 'ContactWidth', 'Probe travel': 'ScaleLength'},
          specs={'Probe diameter': 'ProbeDiameter', 'Scale interval': lambda d: mm(d['ScaleLength']/5),
                 'Bridge': 'Aluminum', 'Probe': 'Brass'},
          seat={'Probe offset': 'Deflection', 'Reference span': 'Span'},
          description='A three-point bridge with a sliding probe for checking belt deflection over a chosen span.',
          application='Set Span to the spacing between supports and change Deflection to position the center contact.',
          principle='Six grooves divide the available travel into five equal steps. A separate force measurement is needed to infer tension.',
          keywords=['belt gauge', 'belt tension gauge', 'натяг ременя', 'вимірювач прогину ременя'],
          notes={'Deflection': 'Displacement of the center probe, limited to the range from zero to ScaleLength.'})


def chains(build=build):
    group, family = 'motion/chain-components', 'chain-component'
    # Pitch, tooth count, and bore. Roller and side-plate proportions match
    # the single-strand chain in chain_drives.py.
    wheels = [(12.7, 12, 12), (6.35, 12, 6), (9.525, 18, 12), (12.7, 24, 15),
              (15.875, 18, 20), (19.05, 24, 25)]
    build(group, 'roller-chain-sprocket', 'Roller chain sprocket', sprocket,
          [dict(Pitch=p, Teeth=z, Bore=b, RollerDiameter=.6*p, ToothWidth=.42*p) for p, z, b in wheels],
          family=family, units={'Teeth': ''},
          options={'Pitch': 'Pitch', 'Teeth': 'Teeth', 'Bore': 'Bore'},
          specs={'Pitch diameter': lambda d: mm(d['Pitch']/sin(pi/d['Teeth'])),
                 'Tooth width': 'ToothWidth', 'Roller diameter': 'RollerDiameter', 'Material': 'Steel'},
          seat={'Shaft diameter': 'Bore', 'Hub width': lambda d: mm(.94*d['Pitch']),
                'Hub diameter': lambda d: mm(d['Bore'] + .62*d['Pitch'])},
          description='Single-row sprocket with a bored hub and circular roller pockets.',
          application='Choose pitch and tooth count for the required ratio. Match roller size and tooth width to the chain.',
          principle='The pitch circle joins adjacent roller centers by one pitch. Pockets use simplified entry relief for layout.',
          keywords=['sprockets', 'roller chain', 'зірочка', 'зірочки', 'ланцюгова зірочка', 'зірка ланцюга'],
          notes={'Teeth': 'Whole number of pockets. Check hub clearance when reducing this count.',
                 'RollerDiameter': 'Keep close to 60% of pitch for this pocket profile.'})
    build(group, 'chain-connecting-link', 'Chain connecting link', link,
          [dict(Pitch=p, InsideGap=.72*p, PinDiameter=.29*p, PlateThickness=.095*p) for p in PITCHES],
          family=family, source='Assembly', bodies=3,
          options={'Pitch': 'Pitch', 'Pin diameter': 'PinDiameter'},
          specs={'Plate thickness': 'PlateThickness', 'Plate height': lambda d: mm(.8*d['Pitch']), 'Material': 'Steel'},
          seat={'Inside gap': 'InsideGap', 'Pin spacing': 'Pitch', 'Clip thickness': lambda d: mm(.036*d['Pitch'])},
          description='Two grooved pins on an outer plate carry a removable cover and a forked spring clip.',
          application='Match the pitch, pin diameter and distance between plates to the two inner links.',
          principle='The spring arms seat in both pin grooves to retain the cover. Hide Spring clip to inspect the grooves. Pitch scales the clip thickness and PinDiameter sets both seats.',
          keywords=['roller chain', 'master link', 'chain link', 'замок ланцюга', 'з’єднувальна ланка'])
    build(group, 'chain-tensioner', 'Sliding chain tensioner', tensioner,
          [dict(RollerDiameter=a, RollerWidth=b, SlotWidth=c, Travel=e)
           for a, b, c, e in [(32, 16, 6.6, 30), (20, 10, 4.5, 15), (25, 12, 5.5, 20), (40, 20, 9, 35), (50, 25, 11, 45)]],
          family=family, source='Assembly', bodies=2,
          options={'Roller diameter': 'RollerDiameter', 'Roller width': 'RollerWidth', 'Travel': 'Travel'},
          specs={'Roller': 'Acetal', 'Arm': 'Steel', 'Axle diameter': lambda d: mm(.3*d['RollerDiameter'])},
          seat={'Mounting slot width': 'SlotWidth', 'Slot length': lambda d: mm(d['SlotWidth']+d['Travel'])},
          description='Smooth idler roller on a slotted steel arm with a headed axle.',
          application='Fit the idler against the slack run and allow clearance for both side plates.',
          principle='The slot permits manual adjustment before the arm is secured. Mounting hardware is separate.',
          keywords=['chain idler', 'chain roller', 'натягувач ланцюга', 'натяжний ролик'])
    build(group, 'chain-pitch-gauge', 'Chain pitch gauge', chain_gauge,
          [dict(Pitch=p, RollerDiameter=.6*p, Thickness=1.5, ExtraLength=0) for p in PITCHES],
          family=family, source='Custom',
          options={'Pitch': 'Pitch', 'Roller diameter': 'RollerDiameter'},
          specs={'Measuring span': lambda d: mm(8*d['Pitch']), 'Plate thickness': 'Thickness', 'Material': 'Steel'},
          seat={'Seat diameter': lambda d: mm(d['RollerDiameter']+.05), 'Extra span': 'ExtraLength'},
          description='A two-seat comparison template spanning eight pitches of a straight roller chain.',
          application='Align the cutouts with the first and ninth rollers. Set ExtraLength to compare a longer span.',
          principle='The bridge clears the intermediate rollers. Seat centers are eight pitches plus the selected allowance apart.',
          keywords=['chain tool', 'chain wear checker', 'шаблон кроку ланцюга', 'калібр ланцюга'],
          notes={'ExtraLength': 'Additional length over the entire eight-pitch span, in millimeters.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('item',nargs='?',choices=['chain-connecting-link'])
    selected = parser.parse_args().item
    if selected:
        def generate(group,slug,*args,**kwargs):
            if slug == selected:
                build(group,slug,*args,**kwargs)
        chains(generate)
        verify_plates(selected)
    else:
        belts()
        cord_and_gauge()
        chains()
        verify_plates('chain-connecting-link')
        verify_plates('chain-tensioner')

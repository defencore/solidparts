"""Editable hardware for machine guards, service panels, frames and cable runs.

Run python3 tools/cad/enclosure_parts.py [item-name ...] from the project root.
All dimensions are nominal millimeters. The layouts omit fasteners and internals.
"""
import sys

from component import build
from hardware import mm
from motion import CHROME, ROOT, STEEL, Part, run
from special_bearings import polymer


def target(body, name, op):
    if op == 'new':
        return dict(name=body, body_name=body, operation='new')
    return dict(name=name, targets=[body], operation=op)


def box(p, body, corner, length, width, height, name=None, op='join'):
    p.add('solid.box', corner=corner, length=length, width=width, height=height,
          **target(body, name, op if name else 'new'))


def round_bar(p, body, base, diameter, length, name=None, axis='Z', op='join'):
    p.add('solid.cylinder', base=base, diameter=diameter, height=length, axis=axis,
          **target(body, name, op if name else 'new'))


def drill(p, body, base, diameter, length, name, axis='Z'):
    round_bar(p, body, base, diameter, length, name, axis, 'cut')


def angle(p, name, expression):
    p.add('parameters.add', name=name, expression=expression, unit='deg')


def lengths(p, **values):
    for name, expr in values.items():
        p.add('parameters.add', name=name, expression=expr)


def pivot_y(p, body, z, expr):
    p.add('solid.move', name=body+' origin', bodies=[body], translate=[0,0,'-'+z])
    p.add('solid.move', name=body+' swing', bodies=[body], axis=[0,1,0],
          angle=expr, translate=[0,0,z])


def pair(p, body, y, pitch, depth, diameter='HoleDiameter', z='-1 mm', prefix=''):
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        drill(p, body, [sign + pitch + '/2', y, z], diameter, depth, prefix + side + ' fixing')


def hinge(d):
    # Flat mounting surfaces share Z=0. Knuckles alternate along the Y axis.
    p = Part(**d, Gap=.2, Inside='BarrelDiameter/2 + Gap', Third='Length/3')
    angle(p, 'FoldAngle', '0 deg')
    for body, left in [('Frame leaf', True), ('Lid leaf', False)]:
        x = '-Width/2' if left else 'Inside'
        box(p, body, [x, '-Length/2', 0], 'Width/2-Inside', 'Length', 'Thickness')
        for i in ([0, 2] if left else [1]):
            y = f'-Length/2 + Third*{i} + Gap/2'
            span = 'Third-Gap'
            start = '-Inside-Thickness/2' if left else 'BarrelDiameter*0.2'
            box(p, body, [start, y, 0], 'Inside + Thickness/2 - BarrelDiameter*0.2',
                span, 'Thickness', f'Knuckle web {i+1}')
            round_bar(p, body, [0, y, 'BarrelDiameter/2'], 'BarrelDiameter', span,
                      f'Knuckle {i+1}', 'Y')
        drill(p, body, [0, '-Length/2-1 mm', 'BarrelDiameter/2'], 'PinDiameter+Gap',
              'Length+2 mm', body + ' journal', 'Y')
        for sign, end in [('-', ' lower'), ('', ' upper')]:
            drill(p, body, ['-ColumnPitch/2' if left else 'ColumnPitch/2', sign + 'RowPitch/2', -1],
                  'HoleDiameter', 'Thickness+2 mm', body + end + ' fixing')
    round_bar(p, 'Pin', [0, '-Length/2', 'BarrelDiameter/2'], 'PinDiameter', 'Length', axis='Y')
    round_bar(p, 'Pin', [0, 'Length/2', 'BarrelDiameter/2'], 'BarrelDiameter*0.85',
              'Thickness', 'Pin head', 'Y')
    pivot_y(p, 'Lid leaf', 'BarrelDiameter/2', '-max(0 deg,min(180 deg,FoldAngle))')
    p.finish(['Frame leaf', 'Lid leaf'], STEEL)
    p.finish('Pin', CHROME)
    return p


def bumper(d):
    p = Part(**d, Land='Height*0.3')
    p.add('sketch.create', name='Rubber profile', plane='XZ')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['HoleDiameter/2', 0], ['Diameter/2', 0], ['Diameter/2', '-Land'],
        ['Diameter*0.43', '-Height*0.94'], ['Diameter*0.39', '-Height'],
        ['RecessDiameter/2', '-Height'], ['RecessDiameter/2', '-Land'], ['HoleDiameter/2', '-Land']])
    p.add('sketch.finish')
    p.add('solid.revolve', name='Turn bumper', body_name='Bumper', axis='Z')
    polymer(p, ['Bumper'], 'Bumper rubber', '#333640', 1.15)
    return p


def slide(d):
    p = Part(**d, Offset='max(0 mm,min(Extension,Length*0.65))', Web='Width-2*Wall',
             Room='Height-2*Wall', Play=.2)
    box(p, 'Fixed rail', [0, '-Width/2', 0], 'Length', 'Width', 'Height')
    box(p, 'Fixed rail', [-1, '-Web/2', 'Wall'], 'Length+2 mm', 'Web', 'Room', 'Rail bed', 'cut')
    box(p, 'Fixed rail', [-1, '-Web/2+Wall', 'Height-Wall-1 mm'], 'Length+2 mm', 'Web-2*Wall',
        'Wall+2 mm', 'Rail opening', 'cut')
    box(p, 'Slide', ['Offset', '-Web/2+Play', 'Wall+Play'], 'Length', 'Web-2*Play', 'Room-2*Play')
    box(p, 'Slide', ['Offset', '-Web/2+Wall+Play', 'Height-Wall-Play'], 'Length', 'Web-2*Wall-2*Play',
        'Wall+Play', 'Raised runner')
    for i, x in enumerate(['Length*0.1', 'Length/2', 'Length*0.9']):
        drill(p, 'Fixed rail', [x, 0, -1], 'HoleDiameter', 'Wall+2 mm', f'Frame fixing {i+1}')
        drill(p, 'Slide', ['Offset+' + x, 0, 0], 'HoleDiameter', 'Height+1 mm', f'Slide fixing {i+1}')
    p.finish('Fixed rail', STEEL)
    p.finish('Slide', '#586572', material='Aluminum')
    return p


def bolt(d):
    p = Part(**d, Plate='Diameter/4', AxisHeight='Plate+Diameter*0.85',
             Shift='min(Length*0.22,max(0 mm,Retraction))')
    box(p, 'Base', ['-Length/2', '-Width/2', 0], 'Length', 'Width', 'Plate')
    box(p, 'Keeper', ['Length*0.6', '-Width/2', 0], 'Length/5', 'Width', 'Plate')
    for sign, side in [('-', 'Near '), ('', 'Far ')]:
        row = sign + 'Width*0.36'
        pair(p, 'Base', row, '(Length*0.76)', 'Plate+2 mm', prefix=side)
        drill(p, 'Keeper', ['Length*0.7', row, -1], 'HoleDiameter', 'Plate+2 mm', side + 'keeper fixing')
    for i, (body, start) in enumerate([('Base', '-Length*0.42'), ('Base', 'Length*0.28'),
                                       ('Keeper', 'Length*0.63')]):
        box(p, body, [start, '-Diameter*0.76', 'Plate'], 'Length*0.14', 'Diameter*1.52',
            'Diameter*0.85', f'Barrel seat {i+1}')
        round_bar(p, body, [start, 0, 'AxisHeight'], 'Diameter*1.52', 'Length*0.14',
                  f'Guide {i+1}', 'X')
        drill(p, body, [start + '-1 mm', 0, 'AxisHeight'], 'Diameter+0.4 mm',
              'Length*0.14+2 mm', f'Guide bore {i+1}', 'X')
    round_bar(p, 'Bolt', ['-Length*0.43-Shift', 0, 'AxisHeight'], 'Diameter', 'Length*1.22', axis='X')
    round_bar(p, 'Bolt', ['Length*0.11-Shift', 0, 'AxisHeight'], 'Diameter*0.52',
              'Diameter*1.5', 'Thumb post')
    round_bar(p, 'Bolt', ['Length*0.11-Shift', 0, 'AxisHeight+Diameter*1.5'], 'Diameter*1.2',
              'Diameter*0.55', 'Thumb button')
    p.finish(['Base', 'Keeper'], STEEL)
    p.finish('Bolt', CHROME)
    return p


def latch(d):
    p = Part(**d, Stem='BarrelDiameter*0.55', Lip='BarrelDiameter*0.16', Gap=.15)
    angle(p, 'CamAngle', '0 deg')
    p.cylinder('Latch barrel', 'BarrelDiameter', 'Grip-Gap', 'Gap-Grip', body_name='Barrel')
    p.cylinder('Bezel', 'BarrelDiameter*1.32', 'Lip', 0, 'join')
    p.cylinder('Rotor seat', 'Stem+Gap', 'Grip+Lip+1 mm', '-Grip', 'cut')
    p.cylinder('Spindle', 'Stem', 'Lip+Grip+Gap', '-Grip', body_name='Rotor')
    p.cylinder('Slotted head', 'BarrelDiameter*0.91', 'Lip', 'Lip+Gap', 'join', targets=['Rotor'])
    box(p, 'Rotor', ['-BarrelDiameter/3', '-BarrelDiameter/16', 'Lip*1.42+Gap'],
        'BarrelDiameter*2/3', 'BarrelDiameter/8', 'Lip', 'Driver slot', 'cut')
    box(p, 'Rotor', [0, '-CamWidth/2', '-Grip-Thickness'], 'Reach-CamWidth/2',
        'CamWidth', 'Thickness', 'Latch arm')
    for i, x in enumerate([0, 'Reach-CamWidth/2']):
        round_bar(p, 'Rotor', [x, 0, '-Grip-Thickness'], 'CamWidth', 'Thickness', f'Cam end {i+1}')
    p.add('solid.move', name='Turn cam', bodies=['Rotor'], axis=[0,0,1],
          angle='max(0 deg,min(90 deg,CamAngle))')
    p.finish('Barrel', '#586572')
    p.finish('Rotor', CHROME)
    return p


def contact(d):
    p = Part(**d, Side='(Width+Gap)/2', Pitch='Length-Width')
    for label, y in [('Sensor', 'Side'), ('Magnet', '-Side')]:
        box(p, label, ['-Pitch/2', y+'-Width/2', 0], 'Pitch', 'Width', 'Height*0.52')
        for sign, end in [('-', ' left'), ('', ' right')]:
            round_bar(p, label, [sign+'Pitch/2', y, 0], 'Width', 'Height*0.52', label + end + ' lug')
        pair(p, label, y, 'Pitch', 'Height', prefix=label + ' ')
        box(p, label, ['-Pitch/2+HoleDiameter', y+'-Width/2', 'Height*0.52'], 'Pitch-2*HoleDiameter',
            'Width', 'Height*0.48', label + ' case')
    # Exit through the long outside wall, away from the fixing holes and the mating magnet.
    for i, x in enumerate(['-Pitch/2+HoleDiameter+Width/3', '-Pitch/2+HoleDiameter+Width*2/3']):
        round_bar(p, 'Sensor', [x, 'Side+Width/2', 'Height*0.75'], 'Height/6', 'Width',
                  f'Lead {i+1}', 'Y')
    polymer(p, ['Sensor'], 'Switch shell', '#384451', 1.15)
    polymer(p, ['Magnet'], 'Magnet shell', '#b4bbc3', 1.15)
    return p


def catch(d):
    p = Part(**d, FaceWidth='Pitch-HoleDiameter*2', Wall='Width/6', Pocket='FaceWidth-Wall*2')
    box(p, 'Housing', ['-Length/2', '-Width/2', 0], 'Length', 'Width', 'Wall')
    pair(p, 'Housing', 0, 'Pitch', 'Wall+2 mm')
    box(p, 'Housing', ['-FaceWidth/2', '-Width/2', 'Wall'], 'FaceWidth', 'Width', 'Height-Wall',
        'Magnet surround')
    box(p, 'Housing', ['-Pocket/2', '-Width/2+Wall', 'Wall'], 'Pocket', 'Width-2*Wall',
        'Height', 'Magnet pocket', 'cut')
    box(p, 'Magnet', ['-Pocket/2', '-Width/2+Wall', 'Wall'], 'Pocket', 'Width-2*Wall', 'Height-Wall+0.5 mm')
    box(p, 'Strike', ['-Length/2', '-Width/2', 'Height+Gap+0.5 mm'], 'Length', 'Width', 'Wall')
    pair(p, 'Strike', 0, 'Pitch', 'Wall+2 mm', z='Height+Gap-0.5 mm', prefix='Strike ')
    polymer(p, ['Housing'], 'Catch housing', '#44474c', 1.1)
    p.finish('Strike', STEEL)
    p.finish('Magnet', '#717880')
    return p


def handle(d):
    p = Part(**d, AxisHeight='Height-GripDiameter/2', Foot='GripDiameter*1.25')
    round_bar(p, 'Handle', ['-Pitch/2-GripDiameter/2', 0, 'AxisHeight'], 'GripDiameter',
              'Pitch+GripDiameter', axis='X')
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        x = sign + 'Pitch/2'
        round_bar(p, 'Handle', [x, 0, 0], 'GripDiameter*0.84', 'AxisHeight', side + ' post')
        round_bar(p, 'Handle', [x, 0, 0], 'Foot', 'GripDiameter/4', side + ' foot')
        drill(p, 'Handle', [x, 0, -1], 'HoleDiameter', 'MountDepth+1 mm', side + ' socket')
    p.finish('Handle', '#69727b', material='Aluminum')
    return p


def hardware(group, slug, name, make, keys, sizes, **fields):
    if len(sys.argv) > 1 and slug not in sys.argv[1: ]:
        return
    rows = [dict(zip(keys.split(), row, strict=True)) for row in sizes]
    build('enclosures/' + group, slug, name, make, rows, **fields)
    if make in (contact, push_bar, hasp, hinge, latch, window_handle, draw_latch, caster, hanger, closer, floor_lock):
        for path in (ROOT.parent / 'enclosures' / group / slug).rglob('*.sc'):
            verify_fit(path, make)


def verify_fit(path, make):
    """Check the installed geometry in memory, leaving each file at its catalog pose."""
    p = Part()
    if make == contact:
        # Reserve room for a screw head and driver above each mounting ear.
        for i, x in enumerate(['-Pitch/2', 'Pitch/2']):
            for j, y in enumerate(['-Side', 'Side']):
                round_bar(p, f'Driver {i}.{j}', [x, y, 'Height*0.52+0.05 mm'],
                          'HoleDiameter*1.85', 'Height')
    elif make == hasp:
        # The tightest pose places the crown center on the flap midplane.
        p.add('parameters.change', changes={'FlapAngle': 'atan((Crown-Stand)/Distance)'})
    elif make == push_bar:
        p.add('inspect.interference')
        p.add('parameters.change', changes={'Press': 'Stroke'})
    else:
        key, values = {
            hinge: ('FoldAngle', (0,90,180)), latch: ('CamAngle', (0,45,90)),
            window_handle: ('HandleAngle', (0,45,90)), draw_latch: ('LeverAngle', (0,45,65,75,85)),
            caster: ('Travel', (-50,0,75)), hanger: ('Travel', (-50,0,75)),
            floor_lock: ('PedalAngle', (0,10,20,30,40)), closer: ('DoorAngle', (0,30,60,90)),
        }[make]
        for i, v in enumerate(values):
            if i:
                p.add('inspect.interference')
            unit = 'mm' if key == 'Travel' else 'deg'
            p.add('parameters.change', changes={key: f'{v} {unit}'})
    p.add('inspect.interference')
    results = run(p.steps, '--in', path)
    assert all(not r.get('errors') for r in results), path


def push_bar(d):
    p = Part(**d, EndWidth='Height*0.6', Travel='max(0 mm,min(Stroke,Press))',
             Pad='Height*0.35', Rail='Length-2*EndWidth', Tongue='Height/5',
             GuideLength='EndWidth*0.42+1 mm', GuideTop='Depth-(Pad-Tongue)/2')
    for name,x in [('Left','-Length/2'), ('Right','Length/2-EndWidth')]:
        box(p, name, [x,'-Height/2',0], 'EndWidth','Height','Depth')
        for i,y in enumerate(['Height*0.28','-Height*0.28']):
            drill(p, name, [x+'+EndWidth/2',y,-1], 'Hole','Depth+2 mm',f'{name} fixing {i+1}')
    box(p, 'Backplate', ['-Rail/2','-Height/2',0], 'Rail','Height','Depth-Pad-Stroke')
    box(p, 'Push rail', ['-Rail/2+1 mm','-Height*0.4','Depth-Pad-Travel'],
        'Rail-2 mm','Height*0.8','Pad')
    # Captive end guides keep the rail supported throughout the stroke.
    for name, x in [('Left', '-Rail/2+1 mm-GuideLength'), ('Right', 'Rail/2-1 mm')]:
        box(p, name, [x+'-0.2 mm','-Tongue/2-0.2 mm','GuideTop-Tongue-Stroke-0.2 mm'],
            'GuideLength+0.4 mm','Tongue+0.4 mm','Tongue+Stroke+0.4 mm', name+' slot','cut')
        box(p, 'Push rail', [x,'-Tongue/2','GuideTop-Tongue-Travel'],
            'GuideLength','Tongue','Tongue', name+' tongue')
    p.finish(['Left','Right','Backplate'], '#454c54', material='Aluminum')
    p.finish('Push rail', CHROME, material='Aluminum')
    return p


def panels():
    hardware('handles', 'push-bar', 'Panel push bar', push_bar,
             'Length Height Depth Hole Stroke Press',
             [(320,36,28,5.5,6,0),(180,30,24,4.5,5,0),(450,45,36,6.6,8,0),(600,50,42,6.6,10,0)],
             options={'Length':'Length','Height':'Height','Depth':'Depth'},
             specs={'Stroke':'Stroke','Material':'Aluminum'},
             seat={'Mounting hole':'Hole','Horizontal pitch':lambda d:mm(d['Length']-.6*d['Height']),
                   'Vertical pitch':lambda d:mm(.56*d['Height'])},
             description='Recessing push rail with sliding tongues in two fixed end blocks and a backing plate.',
             application='Check the panel fixing pattern and travel of a wide mechanical control.',
             principle='Press moves the rail inward up to Stroke. The return spring and latch linkage are omitted.',
             keywords=['push bars','push plate','натискна планка','натискна ручка'], bodies=4, source='Assembly')
    hardware('hinges', 'butt-hinge', 'Three-knuckle butt hinge', hinge,
             'Length Width Thickness BarrelDiameter PinDiameter HoleDiameter ColumnPitch RowPitch',
             [(50, 42, 1.5, 8, 4, 4.5, 26, 32), (25, 24, 1, 5, 2.5, 3.4, 16, 15),
              (40, 36, 1.4, 7, 3.5, 4.5, 24, 25), (75, 60, 2, 10, 6, 5.5, 40, 50)],
             options={'Leaf length': 'Length', 'Open width': 'Width'},
             specs={'Leaf thickness': 'Thickness', 'Barrel diameter': 'BarrelDiameter',
                    'Pin diameter': 'PinDiameter'},
             seat={'Hole diameter': 'HoleDiameter', 'Across hinge': 'ColumnPitch', 'Along hinge': 'RowPitch'},
             description='Two flat leaves with alternating knuckles and a separate headed pin.',
             application='Lay out a hinged access cover or machine guard with both leaves fully open.',
             principle='Set FoldAngle from 0 deg for two flat leaves to 180 deg for a folded hinge. '
                       'The lid leaf rotates about the headed pin along Y.',
             notes={'FoldAngle':'Rotate the lid leaf from flat (0 deg) to folded (180 deg).'},
             keywords=['door hinge', 'lid hinge', 'петля', 'завіса', 'шарнір', 'петлі'], bodies=3)
    hardware('hinges', 'door-bumper', 'Recessed rubber stop', bumper,
             'Diameter Height HoleDiameter RecessDiameter',
             [(20, 12, 4.5, 9.5), (12, 8, 3.4, 6.5), (25, 15, 5.5, 11), (32, 20, 6.6, 14)],
             options={'Base diameter': 'Diameter', 'Height': 'Height'},
             specs={'Material': 'Rubber', 'Head recess': 'RecessDiameter'},
             seat={'Clearance hole': 'HoleDiameter', 'Seat thickness': lambda d: mm(.3*d['Height'])},
             description='Tapered rubber bumper with a recessed screw seat and a flat base.',
             application='Limit lid travel or set the closed gap of a service panel.',
             principle='The screw clamps the base below the contact face. Height gives the uncompressed '
                       'dimension.',
             keywords=['door stop', 'buffer', 'rubber foot', 'відбійник', 'упор', 'гумова ніжка', 'обмежувач'])
    hardware('hinges', 'drawer-slide', 'Captive drawer slide', slide,
             'Length Width Height Wall HoleDiameter Extension',
             [(200, 27, 10, 2, 4.5, 80), (100, 20, 8, 1.5, 3.4, 40),
              (300, 35, 12, 2.5, 5.5, 120), (450, 45, 15, 3, 6.6, 180)],
             options={'Closed length': 'Length', 'Width': 'Width', 'Height': 'Height'},
             specs={'Extension': 'Extension', 'Maximum travel': lambda d: mm(.65*d['Length'])},
             seat={'Mounting hole': 'HoleDiameter', 'Hole pitch': lambda d: mm(.4*d['Length'])},
             description='Two sections with a T-shaped runner retained by the lips of a fixed rail.',
             application='Check tray clearance and access to equipment inside a cabinet.',
             principle='Set Extension to move the runner along X. The layout maintains at least 35% overlap. '
                       'Mounting screws and stops are omitted.',
             keywords=['drawer track', 'telescopic slide', 'tray slide', 'напрямна', 'висувна шухляда',
                       'профіль'],
             bodies=2, notes={'Extension': 'Translation from closed, limited to 65% of Length.'})
    hardware('handles', 'bridge-handle', 'Bridge pull handle', handle,
             'Pitch Height GripDiameter HoleDiameter MountDepth',
             [(96, 36, 14, 5, 12), (64, 28, 10, 4, 9), (128, 42, 16, 6, 14), (160, 50, 20, 8, 18)],
             options={'Mounting pitch': 'Pitch', 'Height': 'Height', 'Grip diameter': 'GripDiameter'},
             specs={'Material': 'Aluminum', 'Finger clearance': lambda d: mm(d['Height']-d['GripDiameter'])},
             seat={'Socket diameter': 'HoleDiameter', 'Socket depth': 'MountDepth',
                   'Foot diameter': lambda d: mm(1.25*d['GripDiameter'])},
             description='Round bridge handle with raised feet and two blind mounting sockets.',
             application='Place pulls on service drawers, removable equipment panels and doors.',
             principle='Mount the feet on Z = 0. Pitch sets the hole spacing. Threads are shown at nominal '
                       'diameter.',
             keywords=['pull handle', 'cabinet handle', 'ручка', 'ручка-скоба', 'ручки', 'ручка для дверцят'])


def closures():
    hardware('latches', 'slide-bolt', 'Surface slide bolt', bolt,
             'Length Width Diameter HoleDiameter Retraction',
             [(80, 32, 8, 4.5, 0), (50, 22, 5, 3.4, 0), (100, 40, 10, 5.5, 0), (140, 52, 14, 6.6, 0)],
             options={'Base length': 'Length', 'Width': 'Width', 'Bolt diameter': 'Diameter'},
             specs={'Stroke': lambda d: mm(.22*d['Length']), 'Base thickness': lambda d: mm(d['Diameter']/4)},
             seat={'Mounting hole': 'HoleDiameter', 'Fixing row pitch': lambda d: mm(.72*d['Width']),
                   'Keeper gap': lambda d: mm(.1*d['Length'])},
             description='A sliding pin and thumb button in two raised guides with a separate keeper.',
             application='Check bolt engagement and panel clearance across a cabinet seam.',
             principle='Retraction moves the bolt away from the keeper. Set it to the full stroke to check '
                       'the open position.',
             keywords=['barrel bolt', 'door bolt', 'засув', 'шпінгалет', 'засувка'], bodies=3,
             notes={'Retraction': 'Travel away from the keeper, limited to 22% of Length.'})
    hardware('latches', 'quarter-turn-latch', 'Quarter-turn cam latch', latch,
             'BarrelDiameter Grip Reach CamWidth Thickness',
             [(18, 20, 35, 14, 3), (12, 12, 22, 10, 2), (16, 16, 28, 12, 2.5), (22, 28, 45, 18, 4)],
             options={'Barrel diameter': 'BarrelDiameter', 'Grip': 'Grip', 'Reach': 'Reach'},
             specs={'Cam width': 'CamWidth', 'Cam thickness': 'Thickness'},
             seat={'Bezel diameter': lambda d: mm(1.32*d['BarrelDiameter']), 'Panel to cam': 'Grip'},
             description='Slotted panel latch with a circular bezel, spindle and straight round-ended cam.',
             application='Place the bezel on a cabinet panel and check the swing radius behind the opening.',
             principle='Change CamAngle from 0 deg to 90 deg to turn the spindle and cam together. Grip is '
                       'the panel-to-cam distance. Reach sets the swept radius.',
             notes={'CamAngle':'Turn the cam from 0 deg to 90 deg around the spindle axis.'},
             keywords=['rotary latch', 'panel lock', 'cam lock', 'поворотна засувка', 'замок',
                       'замок шафи'], bodies=2)
    hardware('latches', 'magnetic-contact', 'Magnetic door contact', contact,
             'Length Width Height HoleDiameter Gap',
             [(36, 10, 10, 3.4, 4), (24, 7, 7, 2.4, 2), (42, 12, 12, 3.4, 5), (56, 14, 14, 4.5, 6)],
             options={'Case length': 'Length', 'Case width': 'Width', 'Gap': 'Gap'},
             specs={'Height': 'Height', 'Pair width': lambda d: mm(2*d['Width']+d['Gap']),
                    'Width with leads': lambda d: mm(3*d['Width']+d['Gap'])},
             seat={'Fixing pitch': lambda d: mm(d['Length']-d['Width']), 'Mounting hole': 'HoleDiameter'},
             description='Separate switch and magnet housings with mounting ears and two short lead exits.',
             application='Reserve space for a panel position sensor and its mating magnet.',
             principle='Gap controls the physical separation of the housings. The leads exit the outer side '
                       'of the switch. Confirm the sensing distance for the chosen switch.',
             keywords=['reed switch', 'magnetic switch', 'position sensor', 'геркон',
                       'магнітний контакт', 'датчик дверей'],
             bodies=2)
    hardware('latches', 'magnetic-catch', 'Magnetic panel catch', catch,
             'Length Width Height Pitch HoleDiameter Gap',
             [(48, 14, 14, 38, 4.5, 3), (32, 10, 10, 25, 3.4, 2), (60, 16, 16, 48, 5.5, 4), (80, 20, 20, 64, 6.6, 5)],
             options={'Case length': 'Length', 'Width': 'Width', 'Height': 'Height'},
             specs={'Strike gap': 'Gap', 'Strike thickness': lambda d: mm(d['Width']/6)},
             seat={'Mounting pitch': 'Pitch', 'Mounting hole': 'HoleDiameter'},
             description='Magnet in a recessed housing with a matching flat steel strike plate.',
             application='Fit a removable cover or a small unlatched door to a frame.',
             principle='The magnet projects 0.5 mm above its case. Set Gap to zero for the closed position.',
             keywords=['magnetic latch', 'magnet holder', 'cupboard catch', 'магнітна засувка',
                       'магнітний фіксатор'],
             bodies=3)


def bracket(d):
    p = Part(**d, Center='Leg*0.6', Rib='Thickness*0.8')
    box(p, 'Angle', [0, '-Width/2', 0], 'Leg', 'Width', 'Thickness')
    box(p, 'Angle', [0, '-Width/2', 'Thickness'], 'Thickness', 'Width', 'Leg-Thickness', 'Upright')
    for i, sign in enumerate(['-', '']):
        y = sign + 'Pitch/2'
        drill(p, 'Angle', ['Center', y, -1], 'HoleDiameter', 'Thickness+2 mm', f'Base hole {i+1}')
        drill(p, 'Angle', [-1, y, 'Center'], 'HoleDiameter', 'Thickness+2 mm', f'Panel hole {i+1}', 'X')
    p.add('sketch.create', name='Gusset profile', plane='XZ', offset='-Rib/2')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['Thickness', '-Thickness'], ['Leg*0.82', '-Thickness'], ['Thickness', '-Leg*0.82']])
    p.add('sketch.finish')
    p.add('solid.extrude', name='Center gusset', distance='Rib', operation='join', targets=['Angle'])
    p.finish('Angle', STEEL, material='Aluminum')
    return p


def channel(d):
    p = Part(**d, Opening='Width*0.57', Height='Depth-Wall', EndRadius='SlotWidth/2',
             Span='SlotLength-SlotWidth')
    box(p, 'Channel', ['-Length/2', '-Width/2', 0], 'Length', 'Width', 'Depth')
    box(p, 'Channel', ['-Length/2-1 mm', '-Width/2+Wall', 'Wall'], 'Length+2 mm', 'Width-2*Wall',
        'Height-Wall', 'Inside channel', 'cut')
    box(p, 'Channel', ['-Length/2-1 mm', '-Opening/2', 'Height-1 mm'], 'Length+2 mm', 'Opening',
        'Wall+2 mm', 'Slot between lips', 'cut')
    p.add('parameters.add', name='SlotCount', unit='', expression='max(1,floor(Length/Pitch))')
    p.add('parameters.add', name='FirstSlot', expression='-(SlotCount-1)*Pitch/2')
    box(p, 'Channel', ['FirstSlot-Span/2', '-EndRadius', -1], 'Span', 'SlotWidth', 'Wall+2 mm',
        'Slot web', 'cut')
    for i, x in enumerate(['FirstSlot-Span/2', 'FirstSlot+Span/2']):
        drill(p, 'Channel', [x, 0, -1], 'SlotWidth', 'Wall+2 mm', f'Slot end {i+1}')
    p.add('solid.pattern.rectangular', name='Mounting slots', features=['Slot web', 'Slot end 1', 'Slot end 2'],
          dir1=[1, 0, 0], count1='SlotCount', spacing1='Pitch')
    p.finish('Channel', STEEL)
    return p


def caster(d):
    p = Part(**d, Radius='WheelDiameter/2', Fork='TreadWidth/2+1 mm', Plate='AxleDiameter*0.45',
             Top='WheelDiameter+AxleDiameter', Span='Fork*2+Plate*2', Core='WheelDiameter*0.68',
             EarWidth='WheelDiameter*0.52', Travel=0)
    angle(p, 'WheelAngle', '-360 deg*Travel/(pi*WheelDiameter)')
    box(p, 'Fork', ['-PlateWidth/2', '-PlateLength/2', 'Top'], 'PlateWidth', 'PlateLength', 'Plate')
    for i, y in enumerate(['-PitchY/2', 'PitchY/2']):
        pair(p, 'Fork', y, 'PitchX', 'Plate+2 mm', z='Top-1 mm', prefix=f'Row {i+1} ')
    for i, x in enumerate(['-Fork-Plate', 'Fork']):
        box(p, 'Fork', [x, '-EarWidth/2', 'Radius'], 'Plate', 'EarWidth', 'Top-Radius', f'Leg {i+1}')
        round_bar(p, 'Fork', [x, 0, 'Radius'], 'EarWidth', 'Plate', f'Ear {i+1}', 'X')
    drill(p, 'Fork', ['-Span/2-1 mm', 0, 'Radius'], 'AxleDiameter+0.2 mm', 'Span+2 mm', 'Cross hole', 'X')
    round_bar(p, 'Axle', ['-Span/2', 0, 'Radius'], 'AxleDiameter', 'Span', axis='X')
    for i, x in enumerate(['-Span/2-Plate/2', 'Span/2']):
        round_bar(p, 'Axle', [x, 0, 'Radius'], 'AxleDiameter*1.6', 'Plate/2', f'Head {i+1}', 'X')
    for body, outside, inside in [('Hub', 'Core', 'AxleDiameter+0.2 mm'), ('Tire', 'WheelDiameter', 'Core')]:
        round_bar(p, body, ['-TreadWidth/2', 0, 'Radius'], outside, 'TreadWidth', axis='X')
        drill(p, body, ['-TreadWidth/2-1 mm', 0, 'Radius'], inside, 'TreadWidth+2 mm', body+' bore', 'X')
    for i in range(6):
        drill(p, 'Hub', ['-TreadWidth/2-1 mm',f'WheelDiameter*0.23*cos({i*60} deg)',
                         f'Radius+WheelDiameter*0.23*sin({i*60} deg)'],
              'WheelDiameter*0.125','TreadWidth+2 mm',f'Hub port {i+1}','X')
    p.add('solid.move', name='Wheel origin', bodies=['Hub','Tire'], translate=[0,0,'-Radius'])
    p.add('solid.move', name='Wheel rotation', bodies=['Hub','Tire'], axis=[1,0,0],
          angle='WheelAngle', translate=[0,'Travel','Radius'])
    p.add('solid.move', name='Plate motion', bodies=['Fork','Axle'], translate=[0,'Travel',0])
    p.finish('Fork', STEEL)
    p.finish('Axle', CHROME)
    polymer(p, ['Hub'], 'Wheel core', '#387ba8', 1.35)
    polymer(p, ['Tire'], 'Tread rubber', '#393b44', 1.15)
    return p


def saddle(d):
    p = Part(**d, Outside='Bore+2*Thickness', Foot='Pitch+2*HoleDiameter')
    round_bar(p, 'Saddle', [0, '-Width/2', 0], 'Outside', 'Width', axis='Y')
    box(p, 'Saddle', ['-Outside', '-Width/2-1 mm', '-Outside'], 'Outside*2', 'Width+2 mm',
        'Outside', 'Split at center', 'cut')
    box(p, 'Saddle', ['-Foot/2', '-Width/2', 0], 'Foot', 'Width', 'Thickness', 'Fixing flange')
    drill(p, 'Saddle', [0, '-Width/2-1 mm', 0], 'Bore', 'Width+2 mm', 'Pipe seat', 'Y')
    pair(p, 'Saddle', 0, 'Pitch', 'Thickness+2 mm')
    p.finish('Saddle', STEEL)
    return p


def link(d):
    # The leading tongues of each link fit between the trailing ears of its neighbor.
    p = Part(**d, Height='ClearHeight+2*Wall', Pin='Height*0.26', Ear='Height*0.78',
             Web='Pitch-Height', Play=.2, Half='ClearWidth/2')
    box(p, 'Link', ['-Web/2', '-Half', 0], 'Web', 'ClearWidth', 'Wall')
    for index, (inner, outer, pin) in enumerate([
            ('Half', 'Half+Wall+Play', 'Half+Wall'),
            ('-Half-Wall', '-Half-2*Wall-Play', '-Half-2*Wall-Play')]):
        start = 'Half' if index == 0 else outer
        side = 'Right ' if index == 0 else 'Left '
        box(p, 'Link', ['-Web/2', start, 0], 'Web', '2*Wall+Play', 'Height', side+'bridge')
        for end, x, y, corner in [('nose', 'Pitch/2', inner, 0), ('socket', '-Pitch/2', outer, '-Pitch/2')]:
            box(p, 'Link', [corner, y, '(Height-Ear)/2'], 'Pitch/2', 'Wall', 'Ear', side+end+' web')
            round_bar(p, 'Link', [x, y, 'Height/2'], 'Ear', 'Wall', side+end, 'Y')
        drill(p, 'Link', ['-Pitch/2', outer+'-1 mm', 'Height/2'], 'Pin+2*Play', 'Wall+2 mm',
              side+'pivot hole', 'Y')
        round_bar(p, 'Link', ['Pitch/2', pin, 'Height/2'], 'Pin', 'Wall+Play', side+'pivot', 'Y')
    box(p, 'Link', ['-Web/2', '-Half', 'Height-Wall'], 'Web', 'ClearWidth', 'Wall', 'Top bridge')
    polymer(p, ['Link'], 'Carrier nylon', '#41475a', 1.15)
    return p


def fixtures():
    hardware('framing', 'corner-bracket', 'Gusseted corner bracket', bracket,
             'Leg Width Thickness Pitch HoleDiameter',
             [(30, 30, 3, 16, 5.5), (20, 20, 2, 11, 3.4), (40, 40, 4, 22, 6.6), (50, 50, 5, 28, 9)],
             options={'Leg length': 'Leg', 'Width': 'Width', 'Thickness': 'Thickness'},
             specs={'Material': 'Aluminum', 'Included angle': '90°'},
             seat={'Hole diameter': 'HoleDiameter', 'Pitch': 'Pitch',
                   'Edge to centers': lambda d: mm(.6*d['Leg'])},
             description='Equal-leg mounting angle with four clearance holes and a central gusset.',
             application='Join a perpendicular plate to the base of a frame, cabinet or instrument.',
             principle='The holes on each face straddle the reinforcing rib. Measure both rows from the '
                       'outside corner.',
             keywords=['angle bracket', 'corner brace', 'L bracket', 'кронштейн', 'кутник', 'монтажний кутник'])
    hardware('framing', 'slotted-channel', 'Slotted strut channel', channel,
             'Length Width Depth Wall Pitch SlotLength SlotWidth',
             [(250, 41, 41, 2.5, 50, 28, 14), (150, 21, 15, 1.5, 30, 17, 8),
              (300, 30, 20, 2, 40, 22, 10), (500, 41, 21, 2.5, 50, 28, 14)],
             options={'Length': 'Length', 'Width': 'Width', 'Depth': 'Depth'},
             specs={'Wall': 'Wall', 'Slots': lambda d: str(d['Length']//d['Pitch'])},
             seat={'Slot pitch': 'Pitch', 'Slot length': 'SlotLength', 'Slot width': 'SlotWidth'},
             description='Open steel channel with return lips and a centered pattern of round-ended mounting '
                         'slots.',
             application='Lay out adjustable mounting rails for sensors, clamps or equipment supports.',
             principle='The slot count follows Length and Pitch. Keep at least two pitches of stock and '
                       'leave a web between slots.',
             keywords=['C channel', 'strut channel', 'mounting rail', 'перфорований профіль',
                       'монтажний профіль', 'швелер'])
    hardware('framing', 'fixed-caster', 'Fixed plate caster', caster,
             'WheelDiameter TreadWidth AxleDiameter PlateLength PlateWidth PitchX PitchY HoleDiameter',
             [(50, 20, 6, 60, 46, 32, 44, 6.6), (32, 14, 5, 42, 36, 25, 30, 4.5),
              (75, 25, 8, 80, 60, 42, 60, 8.5), (100, 32, 10, 100, 76, 56, 76, 10.5)],
             options={'Wheel diameter': 'WheelDiameter', 'Tread width': 'TreadWidth'},
             specs={'Axle diameter': 'AxleDiameter',
                    'Overall height': lambda d: mm(d['WheelDiameter']+1.45*d['AxleDiameter']),
                    'Plate length': 'PlateLength', 'Plate width': 'PlateWidth'},
             seat={'Across axle': 'PitchX', 'Along travel': 'PitchY', 'Fixing hole': 'HoleDiameter'},
             description='Rigid mounting fork and headed axle with a separate hub and rubber tire.',
             application='Check ground clearance and wheel packaging for a mobile equipment frame.',
             principle='Change Travel in millimeters to move the fork along Y. The hub and tire rotate '
                       'about the axle according to the distance rolled on the floor at Z = 0.',
             notes={'Travel':'Signed travel along Y. The wheel rolls one revolution per circumference.'},
             keywords=['caster wheel', 'fixed wheel', 'plate castor', 'колесо', 'неповоротне колесо',
                       'коліщатко'],
             bodies=4)
    hardware('cable-routing', 'pipe-saddle', 'Two-hole pipe saddle', saddle,
             'Bore Width Thickness Pitch HoleDiameter',
             [(20, 14, 1.5, 36, 5.5), (10, 10, 1, 22, 4.5), (32, 18, 2, 52, 6.6), (50, 25, 2.5, 76, 8.5)],
             options={'Inside diameter': 'Bore', 'Band width': 'Width'},
             specs={'Thickness': 'Thickness', 'Overall span': lambda d: mm(d['Pitch'] + 2*d['HoleDiameter'])},
             seat={'Mounting pitch': 'Pitch', 'Mounting hole': 'HoleDiameter'},
             description='Half-round steel clamp with a pair of coplanar fixing ears.',
             application='Capture a round tube or conduit in a half-round seat or combine two opposed saddles.',
             principle='The mounting face passes through the tube center. Match Bore to the outside diameter '
                       'plus allowance.',
             keywords=['saddle clamp', 'hose clamp', 'pipe hanger', 'скоба', 'хомут', 'хомут для труб'])
    hardware('cable-routing', 'cable-carrier-link', 'Cable carrier link', link,
             'Pitch ClearWidth ClearHeight Wall',
             [(25, 20, 10, 2), (15, 10, 6, 1.5), (35, 30, 15, 3), (50, 50, 22, 4)],
             options={'Pitch': 'Pitch', 'Inside width': 'ClearWidth', 'Inside height': 'ClearHeight'},
             specs={'Wall': 'Wall', 'Material': 'Nylon'},
             seat={'Pivot diameter': lambda d: mm(.26*(d['ClearHeight']+2*d['Wall'])),
                   'Outside width': lambda d: mm(d['ClearWidth']+4*d['Wall']+.4)},
             description='A single hollow drag-chain link with staggered ears, integral pivots and twin '
                         'crossbars.',
             application='Repeat the link by Pitch along X to lay out a straight cable run beside a moving '
                         'slide.',
             principle='The narrow nose enters the next pair of ears. ClearWidth and ClearHeight define the '
                       'cable passage. '
                       'The link omits bend stops and snap details.',
             keywords=['drag chain', 'cable chain', 'energy chain', 'кабельний ланцюг', 'кабелеукладач',
                       'кабель-канал'])


def stay(d):
    p = Part(**d, Pivot='Width/2', End='Length-Pivot', Start='End-Stroke',
             StudPosition='Start+max(0 mm,min(Stroke,Travel))')
    box(p, 'Strap', ['Pivot', '-Width/2', 0], 'Length-Width', 'Width', 'Thickness')
    for label, x in [('Pivot', 'Pivot'), ('Free', 'End')]:
        round_bar(p, 'Strap', [x, 0, 0], 'Width', 'Thickness', label + ' end')
    for label, x in [('Pivot', 'Pivot'), ('Slot start', 'Start'), ('Slot end', 'End')]:
        drill(p, 'Strap', [x, 0, -1], 'HoleDiameter', 'Thickness+2 mm', label + ' hole')
    box(p, 'Strap', ['Start', '-HoleDiameter/2', -1], 'Stroke', 'HoleDiameter', 'Thickness+2 mm',
        'Sliding slot', 'cut')
    round_bar(p, 'Stud', ['StudPosition', 0, '-Thickness*2'], 'HoleDiameter-0.3 mm',
              'Thickness*3+0.2 mm')
    round_bar(p, 'Stud', ['StudPosition', 0, 'Thickness+0.2 mm'], 'Width*0.8', 'Thickness', 'Head')
    p.finish('Strap', STEEL)
    p.finish('Stud', '#48515e')
    return p


def hanger(d):
    p = Part(**d, Web='WheelDiameter/8', Top='WheelDiameter*0.24', Rim='WheelDiameter*1.18',
             Length='AxlePitch+WheelDiameter*0.8', Near='WheelWidth/2+0.5 mm',
             Back='-Near-Web', Foot='WheelWidth*2.5', Pin='WheelDiameter*0.27', Travel=0)
    angle(p, 'WheelAngle', '360 deg*Travel/(pi*WheelDiameter)')
    box(p, 'Bracket', ['-Length/2', 'Back', '-Drop'], 'Length', 'Web', 'Top+Drop')
    box(p, 'Bracket', ['-Length/2', 'Back', '-Drop'], 'Length', 'Foot', 'Web', 'Foot plate')
    pair(p, 'Bracket', 'Back+Foot*0.65', 'AxlePitch', 'Web+2 mm', z='-Drop-1 mm')
    wheels = []
    for i, x in enumerate(['-AxlePitch/2', 'AxlePitch/2']):
        label = f'Roller {i+1}'
        wheels.append(label)
        round_bar(p, 'Bracket', [x, '-Near', 0], 'Pin', '2*Near', f'Roller stud {i+1}', 'Y')
        round_bar(p, 'Bracket', [x, 'Near', 0], 'Pin*1.5', 'Web/2', f'Retainer {i+1}', 'Y')
        round_bar(p, label, [x, '-WheelWidth/2', 0], 'WheelDiameter', 'WheelWidth', axis='Y')
        for j, y in enumerate(['-WheelWidth/2', 'WheelWidth*0.34']):
            round_bar(p, label, [x, y, 0], 'Rim', 'WheelWidth*0.16', f'Flange {i+1}.{j+1}', 'Y')
        drill(p, label, [x, '-Near', 0], 'Pin+0.2 mm', '2*Near', label+' bore', 'Y')
        for j in range(4):
            drill(p, label, [x+f'+WheelDiameter*0.32*cos({j*90} deg)', '-Near',
                             f'WheelDiameter*0.32*sin({j*90} deg)'],
                  'WheelDiameter*0.12','2*Near',f'Web hole {i+1}.{j+1}','Y')
        p.add('solid.move', name=label+' origin', bodies=[label], translate=['-('+x+')',0,0])
        p.add('solid.move', name=label+' rolling', bodies=[label], axis=[0,1,0],
              angle='WheelAngle', translate=[x+'+Travel',0,0])
    p.add('solid.move', name='Bracket motion', bodies=['Bracket'], translate=['Travel',0,0])
    p.finish('Bracket', STEEL)
    polymer(p, wheels, 'Guide acetal', '#445466', 1.41)
    return p


def closer(d):
    # The door turns about the world origin. The shoe is fixed to the frame.
    p = Part(**d, HingeOffset='Length*0.4', ShoeOffset='Length*1.32',
             ArmWidth='Width*0.46', Plate='Width*0.10', Pin='ArmWidth*0.5',
             Shaft='Width*0.20', Crank='Width*0.22', Wire='Width*0.036',
             Axis='Width*0.475', Above='Width*0.98', Elbow='Above+Plate+0.4 mm',
             Cap='Length*0.54-Plate')
    angle(p, 'DoorAngle', '0 deg')
    angle(p, 'Swing', 'max(0 deg,min(90 deg,DoorAngle))')
    lengths(p, AX='HingeOffset*cos(Swing)', AY='HingeOffset*sin(Swing)',
            GapX='ShoeOffset-AX', Span='sqrt(GapX^2+AY^2)')
    angle(p, 'Bearing', '-atan(AY/GapX)')
    angle(p, 'MainPhase', 'Bearing+acos((Projection^2+Span^2-ReturnArm^2)/(2*Projection*Span))')
    angle(p, 'LinkPhase', 'Bearing-acos((ReturnArm^2+Span^2-Projection^2)/(2*ReturnArm*Span))')
    lengths(p, EX='AX+Projection*cos(MainPhase)', EY='AY+Projection*sin(MainPhase)',
            PistonX='-Crank*sin(MainPhase-Swing)', SpringStart='PistonX+Width*1.3')

    # A longitudinal cutaway exposes the piston, rod and return spring.
    box(p, 'Case', ['-Length*0.3','-Width/2',0], 'Length','Width','Plate')
    for i, y in enumerate(['-Width/4', 'Width/4']):
        for j, x in enumerate(['-Length*0.225','Length*0.625']):
            drill(p, 'Case', [x,y,-1],'HoleDiameter','Plate+2 mm',f'Case fixing {i+1}.{j+1}')
    round_bar(p, 'Case', ['Width/2',0,'Axis'], 'Width*0.76','Cap+Plate-Width/2','Cylinder','X')
    drill(p, 'Case', [0,0,'Axis'], 'Width*0.14+0.2 mm','Width','Rod gland','X')
    drill(p, 'Case', ['Width/2+Plate',0,'Axis'], 'Width*0.58','Cap-Width/2-Plate','Chamber','X')
    box(p, 'Case', ['Width/2+Plate','-Width/2','Plate'], 'Cap-Width/2-Plate','Width/2','Width',
        'Longitudinal section','cut')
    box(p, 'Case', ['-Width*0.4','Width*0.4','Plate'], 'Width*0.8','Plate','Width*0.84','Spindle bracket')
    box(p, 'Case', ['-Width*0.4','-Width*0.4','Width*0.80'], 'Width*0.8','Width*0.82',
        'Width*0.14','Bearing bridge')
    drill(p, 'Case', [0,0,'Width*0.74'],'Shaft+0.2 mm','Width*0.3','Spindle bore')

    # The eccentric pin moves across the slot as its X component pushes the piston.
    box(p, 'Piston', ['-Plate','-Width*0.35','Axis-Plate*0.8'], 'Plate*2','Width*0.7','Plate*1.6')
    box(p, 'Piston', ['-Plate/2-0.1 mm','-Width*0.28',0], 'Plate+0.2 mm','Width*0.56','Width',
        'Yoke slot','cut')
    round_bar(p, 'Piston', ['Plate',0,'Axis'], 'Width*0.14','Width*1.1','Piston rod','X')
    round_bar(p, 'Piston', ['Width*1.2',0,'Axis'], 'Width*0.57','Plate','Piston head','X')
    p.add('solid.move', name='Piston displacement', bodies=['Piston'], translate=['PistonX',0,0])
    p.add('solid.coil', name='Return winding', body_name='Return spring', diameter='Width*0.41',
          section_size='Wire', axis='Z', turns=4, pitch='(Cap-SpringStart-Wire-0.1 mm)/4')
    p.add('solid.move', name='Spring seat', bodies=['Return spring'], axis=[0,1,0], angle='90 deg',
          translate=['SpringStart+Wire/2+0.05 mm',0,'Axis'])
    p.add('solid.move', name='Door hinge', bodies=['Case','Piston','Return spring'],
          axis=[0,0,1], angle='Swing', translate=['AX','AY',0])

    # The input arm, shaft, crank disk and eccentric are one rigid part.
    box(p, 'Arm', [0,'-ArmWidth/2','Above'], 'Projection','ArmWidth','Plate')
    for i,x in enumerate([0,'Projection']):
        round_bar(p, 'Arm', [x,0,'Above'], 'ArmWidth','Plate',f'Arm end {i+1}')
    round_bar(p, 'Arm', [0,0,'Width*0.74'],'Shaft','Above-Width*0.74','Spindle')
    round_bar(p, 'Arm', [0,0,'Width*0.64'],'Width*0.64','Plate','Eccentric disk')
    round_bar(p, 'Arm', [0,'Crank','Width*0.36'],'Plate','Width*0.28','Eccentric pin')
    drill(p, 'Arm', ['Projection',0,'Above-1 mm'],'Pin+0.2 mm','Plate+2 mm','Elbow bore')
    p.add('solid.move', name='Spindle rotation', bodies=['Arm'], axis=[0,0,1],
          angle='MainPhase', translate=['AX','AY',0])
    box(p, 'Link', [0,'-ArmWidth/2','Elbow'], 'ReturnArm','ArmWidth','Plate')
    for i,x in enumerate([0,'ReturnArm']):
        round_bar(p, 'Link', [x,0,'Elbow'], 'ArmWidth','Plate',f'Link end {i+1}')
        drill(p, 'Link', [x,0,'Elbow-1 mm'],'Pin+0.2 mm','Plate+2 mm',f'Link journal {i+1}')
    p.add('solid.move', name='Link rotation', bodies=['Link'], axis=[0,0,1],
          angle='LinkPhase', translate=['EX','EY',0])
    round_bar(p, 'Elbow pin', ['EX','EY','Above-0.2 mm'],'Pin','Elbow+Plate-Above+0.4 mm')
    round_bar(p, 'Elbow pin', ['EX','EY','Elbow+Plate+0.2 mm'],'Pin*1.46','Plate*0.35','Pin head')
    round_bar(p, 'Elbow pin', ['EX','EY','Above-0.2 mm-Plate*0.35'],'Pin*1.46','Plate*0.35','Pin tail')
    box(p, 'Shoe', ['ShoeOffset-ArmWidth*1.5','-ArmWidth/2',0], 'ArmWidth*3','ArmWidth','Plate')
    for i,x in enumerate(['ShoeOffset-ArmWidth','ShoeOffset+ArmWidth']):
        drill(p, 'Shoe', [x,0,-1],'HoleDiameter','Plate+2 mm',f'Shoe fixing {i+1}')
    round_bar(p, 'Shoe', ['ShoeOffset',0,'Plate'],'ArmWidth*0.9','Elbow-Plate-0.2 mm','Shoe post')
    round_bar(p, 'Shoe', ['ShoeOffset',0,'Elbow-0.2 mm'],'Pin','Plate+0.4 mm','Link pin')
    round_bar(p, 'Shoe', ['ShoeOffset',0,'Elbow+Plate+0.2 mm'],'Pin*1.46','Plate*0.35','Pin head')
    p.finish('Case', '#727c8a', material='Aluminum')
    p.finish(['Arm','Shoe'], STEEL)
    p.finish(['Link','Elbow pin','Return spring'], CHROME)
    p.finish('Piston', '#d49842', material='Brass')
    return p


def hasp(d):
    p = Part(**d, Barrel='Thickness*4', Stand='Thickness*2+0.5 mm', Leaf='Stand-Thickness/2',
             Distance='Length*0.73', Loop='EyeDiameter+Thickness*2', Crown='Stand+Thickness+Loop/2',
             Pin='Thickness*1.7', Inside='Width*0.24',
             CrownRadius='sqrt(Distance^2 + (Crown-Stand)^2)')
    angle(p, 'FlapAngle', '0 deg')
    box(p, 'Foot', ['-Length*0.4', '-Width/2', 0], 'Length*0.4-Barrel/2-0.3 mm', 'Width', 'Thickness')
    for i, y in enumerate(['-Width/2', 'Inside+0.2 mm']):
        span = 'Width/2-Inside-0.2 mm'
        box(p, 'Foot', ['-Barrel/2-Thickness', y, 0], 'Barrel/2+Thickness', 'Width/2-Inside-0.2 mm',
            'Stand', f'Bearing block {i+1}')
        round_bar(p, 'Foot', [0, y, 'Stand'], 'Barrel', span, f'Bearing {i+1}', 'Y')
        drill(p, 'Foot', ['-Length*0.24', '-Width*0.28' if i==0 else 'Width*0.28', -1], 'HoleDiameter',
              'Thickness+2 mm', f'Foot fixing {i+1}')
    drill(p, 'Foot', [0, '-Width/2-1 mm', 'Stand'], 'Pin+0.2 mm', 'Width+2 mm', 'Foot journal', 'Y')
    round_bar(p, 'Pivot', [0, '-Width/2', 'Stand'], 'Pin', 'Width', axis='Y')
    box(p, 'Flap', ['Barrel/2+0.3 mm', '-Width/2', 'Leaf'], 'Length-Barrel/2-0.3 mm', 'Width', 'Thickness')
    box(p, 'Flap', [0, '-Inside', 'Leaf'], 'Barrel', '2*Inside', 'Thickness', 'Central web')
    round_bar(p, 'Flap', [0, '-Inside', 'Stand'], 'Barrel', '2*Inside', 'Central knuckle', 'Y')
    drill(p, 'Flap', [0, '-Width/2-1 mm', 'Stand'], 'Pin+0.2 mm', 'Width+2 mm', 'Flap journal', 'Y')
    # The crown sweeps farther than the vertical web as the flap opens.
    box(p, 'Flap', ['Distance-Loop/2-0.5 mm', '-Thickness-0.5 mm', 'Leaf-1 mm'],
        'CrownRadius-Distance+Loop+1 mm',
        '2*Thickness+1 mm', 'Thickness+2 mm', 'Staple slot', 'cut')
    box(p, 'Staple', ['Distance-Loop', '-Width/2', 0], 'Loop*2', 'Width', 'Thickness')
    box(p, 'Staple', ['Distance-Loop/2', '-Thickness', 'Thickness'], 'Loop', 'Thickness*2',
        'Crown-Thickness', 'Staple web')
    round_bar(p, 'Staple', ['Distance', '-Thickness', 'Crown'], 'Loop', 'Thickness*2', 'Staple crown', 'Y')
    drill(p, 'Staple', ['Distance', '-Thickness-1 mm', 'Crown'], 'EyeDiameter', 'Thickness*2+2 mm', 'Eye', 'Y')
    for i, y in enumerate(['-Width*0.3', 'Width*0.3']):
        drill(p, 'Staple', ['Distance', y, -1], 'HoleDiameter', 'Thickness+2 mm', f'Staple fixing {i+1}')
    pivot_y(p, 'Flap', 'Stand', '-max(0 deg,min(90 deg,FlapAngle))')
    p.finish(['Foot', 'Flap'], STEEL)
    p.finish(['Staple', 'Pivot'], '#687482')
    return p


def draw_latch(d):
    p = Part(**d, Gauge='Width*0.08', Rise='Width*0.42', Bar='Width*0.12', Half='Width*0.36',
             Grip='Length*0.31', Keeper='Length*0.53', Journal='Width*0.16')
    angle(p, 'LeverAngle', '0 deg')
    angle(p, 'Lift', 'max(0 deg,min(85 deg,LeverAngle))')
    lengths(p, Throw='Grip*0.42', BailLength='Throw+Keeper')
    # Keep the crossbar level under the lip, then swing it upward after release.
    angle(p, 'BailTilt', 'asin(Throw*sin(Lift)/BailLength)-max(0 deg,Lift-65 deg)')
    box(p, 'Mount', ['-Length*0.36', '-Width/2', 0], 'Length*0.48', 'Width', 'Gauge')
    box(p, 'Catch', ['Keeper-Width*0.36', '-Width/2', 0], 'Width*0.72', 'Width', 'Gauge')
    for i, (sign, y) in enumerate([('-', '-Width*0.24'), ('', 'Width*0.24-Gauge')]):
        box(p, 'Mount', ['-Journal', y, 'Gauge'], '2*Journal', 'Gauge', 'Rise-Gauge', f'Pivot ear {i+1}')
        round_bar(p, 'Mount', [0, y, 'Rise'], '2*Journal', 'Gauge', f'Pivot crown {i+1}', 'Y')
        for body, x, hole_y in [('Mount', '-Grip*0.8', sign+'Width*0.32'), ('Catch', 'Keeper', sign+'Width*0.34')]:
            drill(p, body, [x, hole_y, -1], 'HoleDiameter', 'Gauge+2 mm', f'{body} hole {i+1}')
    drill(p, 'Mount', [0, '-Width/2', 'Rise'], 'Journal+0.2 mm', 'Width', 'Pivot bore', 'Y')
    box(p, 'Lever', ['-Grip', '-Gauge*1.8', 'Rise-Journal*0.8'], 'Grip+Journal', 'Gauge*3.6',
        'Journal*1.6')
    round_bar(p, 'Lever', [0, '-Width*0.26', 'Rise'], 'Journal', 'Width*0.52', 'Hinge pin', 'Y')
    drill(p, 'Lever', ['-Grip*0.42', '-Width/2', 'Rise'], 'Bar+0.2 mm', 'Width', 'Bail seat', 'Y')
    # A closed bail passes through the lever and bears against the return under the keeper.
    round_bar(p, 'Bail', ['-Grip*0.42', '-Half-Gauge', 'Rise'], 'Bar', 'Half*2+Gauge*2', axis='Y')
    for i, y in enumerate(['-Half', 'Half']):
        round_bar(p, 'Bail', ['-Grip*0.42', y, 'Rise'], 'Bar*0.9', 'Keeper+Grip*0.42', f'Bail leg {i+1}', 'X')
    round_bar(p, 'Bail', ['Keeper', '-Half-Gauge', 'Rise'], 'Bar', 'Half*2+Gauge*2', 'Bail end', 'Y')
    box(p, 'Catch', ['Keeper-Bar*1.6', '-Width*0.2', 'Gauge'], 'Bar', 'Width*0.4', 'Rise+Bar-Gauge', 'Hook')
    box(p, 'Catch', ['Keeper-Bar*1.6', '-Width*0.2', 'Rise+Bar'], 'Bar*2.5', 'Width*0.4', 'Gauge', 'Lip')
    pivot_y(p, 'Lever', 'Rise', 'Lift')
    p.add('solid.move',name='Bail origin',bodies=['Bail'],translate=['Throw',0,'-Rise'])
    p.add('solid.move',name='Bail release',bodies=['Bail'],axis=[0,1,0], angle='BailTilt',
          translate=['-Throw*cos(Lift)',0,'Rise+Throw*sin(Lift)'])
    p.finish(['Mount', 'Catch'], STEEL)
    p.finish('Bail', CHROME)
    p.finish('Lever', '#425b73')
    return p


def window_handle(d):
    p = Part(**d, Plate='GripDiameter*0.32', Root='Height-GripDiameter',
             Flange='GripDiameter*1.48', Arm='Length-GripDiameter/2')
    angle(p, 'HandleAngle', '0 deg')
    box(p, 'Rose', ['-Flange/2', '-Pitch/2', 0], 'Flange', 'Pitch', 'Plate')
    for i, y in enumerate(['-Pitch/2', 'Pitch/2']):
        round_bar(p, 'Rose', [0, y, 0], 'Flange', 'Plate', f'Rose end {i+1}')
        drill(p, 'Rose', [0, y, -1], 'HoleDiameter', 'Plate+2 mm', f'Rose hole {i+1}')
    p.cylinder('Hub', 'GripDiameter*1.2', 'Plate', 'Plate', 'join')
    p.cylinder('Handle journal', 'GripDiameter*0.82', 'Plate*2+2 mm', -1, 'cut')
    round_bar(p, 'Lever', [0, 0, 0], 'GripDiameter*0.8', 'Root+GripDiameter/2')
    box(p, 'Lever', ['-Square/2', '-Square/2', '-SpindleLength'], 'Square', 'Square', 'SpindleLength', 'Square drive')
    box(p, 'Lever', ['-GripDiameter/2', 0, 'Root'], 'GripDiameter', 'Arm', 'GripDiameter', 'Hand lever')
    for i, y in enumerate([0, 'Arm']):
        round_bar(p, 'Lever', [0, y, 'Root'], 'GripDiameter', 'GripDiameter', f'Grip cap {i+1}')
    p.add('solid.move', name='Handle rotation', bodies=['Lever'], axis=[0,0,1],
          angle='-max(0 deg,min(90 deg,HandleAngle))')
    p.finish('Rose', STEEL)
    p.finish('Lever', '#596b79', material='Aluminum')
    return p


def articulated():
    hardware('hinges', 'slotted-lid-stay', 'Slotted lid stay', stay,
             'Length Width Thickness Stroke HoleDiameter Travel',
             [(120, 16, 3, 72, 6.5, 32), (75, 12, 2, 42, 4.5, 15),
              (160, 20, 4, 96, 8.5, 45), (220, 26, 5, 140, 10.5, 55)],
             options={'Length': 'Length', 'Stroke': 'Stroke', 'Width': 'Width'},
             specs={'Thickness': 'Thickness', 'Stud diameter': lambda d: mm(d['HoleDiameter']-.3)},
             seat={'Pivot hole': 'HoleDiameter',
                   'Pivot to near end': lambda d: mm(d['Length']-d['Width']-d['Stroke']),
                   'Pivot to far end': lambda d: mm(d['Length']-d['Width'])},
             description='Round-ended steel strap with a sliding headed stud and a separate pivot hole.',
             application='Check the range of pivot spacing as a hinged lid or inspection cover opens.',
             principle='Set Travel from zero to Stroke. The head stays above the guide slot. The stay has no '
                       'locking detent.',
             keywords=['lid support', 'slotted arm', 'door stay', 'упор кришки', 'обмежувач відкривання',
                       'планка з пазом'],
             bodies=2, notes={'Travel': 'Distance from the nearest end of the slot to the stud center.'})
    hardware('hinges', 'door-track-hanger', 'Twin roller track hanger', hanger,
             'WheelDiameter WheelWidth AxlePitch Drop HoleDiameter',
             [(30, 14, 55, 34, 5.5), (20, 10, 36, 24, 4.5), (40, 18, 70, 45, 6.6), (50, 20, 90, 56, 8.5)],
             options={'Tread diameter': 'WheelDiameter', 'Wheel width': 'WheelWidth',
                      'Roller pitch': 'AxlePitch'},
             specs={'Flange diameter': lambda d: mm(d['WheelDiameter']*1.18),
                    'Tread width': lambda d: mm(d['WheelWidth']*.68)},
             seat={'Drop to foot': 'Drop', 'Mounting hole': 'HoleDiameter', 'Hole pitch': 'AxlePitch'},
             description='Twin flanged rollers on a steel hanger with a drilled attachment foot.',
             application='Plan an overhead guide for a sliding door or a removable equipment shield.',
             principle='Set Travel in millimeters along X. Both rollers turn with the travel of the bracket. '
                       'Drop measures from axle height to the mounting face.',
             notes={'Travel':'Signed travel along X. Both wheels roll on their tread diameters.'},
             keywords=['sliding door', 'door hanger', 'trolley', 'підвіс дверей', 'каретка',
                       'ролики для дверей'], bodies=3)
    hardware('hinges', 'hydraulic-door-closer', 'Articulated door closer', closer,
             'Length Width Projection ReturnArm HoleDiameter',
             [(150, 34, 126, 116, 5.5), (110, 28, 95, 86, 4.5), (185, 40, 155, 140, 6.6), (220, 46, 180, 170, 8.5)],
             options={'Case length': 'Length', 'Case width': 'Width', 'Main arm': 'Projection',
                      'Return arm': 'ReturnArm'},
             specs={'Case height': lambda d: mm(.94*d['Width']), 'Door travel': '0–90°'},
             seat={'Mounting hole': 'HoleDiameter', 'Case pitch X': lambda d: mm(.85*d['Length']),
                   'Case pitch Y': lambda d: mm(.5*d['Width']), 'Shoe pitch': lambda d: mm(.92*d['Width']),
                   'Hinge to spindle': lambda d: mm(.4*d['Length']), 'Hinge to shoe': lambda d: mm(1.32*d['Length'])},
             description='Articulated closer with a fixed shoe, coupled arms and a cutaway spring-return cylinder.',
             application='Place the hinge at the origin and check the door swing, elbow clearance and piston stroke.',
             principle='Edit DoorAngle from 0 deg to 90 deg. The case swings about Z, the shoe stays on the frame '
                       'and the crank drives the slotted piston against the spring. Keep the two arm lengths long '
                       'enough to reach the shoe throughout the swing. The cutaway omits hydraulic flow and seals.',
             notes={'DoorAngle':'Door opening from 0 deg to 90 deg about the origin. The shoe is fixed.'},
             keywords=['hydraulic door closer', 'door return', 'доводчик', 'дотягувач дверей'], bodies=7, source='Assembly')
    hardware('latches', 'hinged-hasp', 'Hinged hasp and staple', hasp,
             'Length Width Thickness EyeDiameter HoleDiameter',
             [(72, 24, 2, 8, 4.5), (48, 18, 1.5, 6, 3.4), (90, 30, 2.5, 10, 5.5), (120, 36, 3, 12, 6.6)],
             options={'Flap length': 'Length', 'Width': 'Width', 'Eye diameter': 'EyeDiameter'},
             specs={'Thickness': 'Thickness', 'Pivot diameter': lambda d: mm(d['Thickness']*1.7)},
             seat={'Pivot to staple': lambda d: mm(.73*d['Length']), 'Mounting hole': 'HoleDiameter'},
             description='Slotted hinged flap, pivot pin and a raised staple on a drilled base.',
             application='Check the fit of a hasp across a seam on a service box or a removable cover.',
             principle='Change FlapAngle from 0 deg to 90 deg to swing the flap clear of the eye. '
                       'Use flush fixings beneath the flap.',
             notes={'FlapAngle':'0 deg closes the flap over the staple. 90 deg opens it.'},
             keywords=['door hasp', 'staple plate', 'проушина', 'накладка', 'вушко', 'завіса під замок'],
                       bodies=4)
    hardware('latches', 'draw-latch', 'Bail draw latch', draw_latch,
             'Length Width HoleDiameter',
             [(80, 24, 4.5), (54, 18, 3.4), (100, 30, 5.5), (125, 36, 6.6)],
             options={'Layout length': 'Length', 'Width': 'Width'},
             specs={'Bail crossbar': lambda d: mm(.12*d['Width']), 'Lever arm': lambda d: mm(.31*d['Length'])},
             seat={'Pivot to catch': lambda d: mm(.53*d['Length']), 'Mounting hole': 'HoleDiameter'},
             description='A lever, bail and hooked keeper on two flat mounting plates.',
             application='Lay out a quick-release closure between a machine cover and its frame.',
             principle='Set LeverAngle from 0 deg to 85 deg. The lever draws the bail along the keeper '
                       'until 65 deg, then the bail lifts clear. This release path assumes no preload.',
             keywords=['toggle latch', 'draw catch', 'bail latch', 'важільна засувка', 'стяжна засувка',
                       'замок-жабка'],
             bodies=4, notes={'Length': 'Reference length between the mounting regions.',
                              'LeverAngle':'Lift the lever from 0 deg to 85 deg. Release begins at 65 deg.'})
    hardware('handles', 'window-handle', 'Square spindle window handle', window_handle,
             'Length Height GripDiameter Pitch Square SpindleLength HoleDiameter',
             [(115, 46, 17, 43, 7, 35, 5.5), (85, 35, 14, 38, 6, 25, 4.5),
              (130, 52, 20, 50, 8, 40, 6.6), (150, 60, 24, 60, 8, 50, 6.6)],
             options={'Lever reach': 'Length', 'Height': 'Height', 'Spindle square': 'Square'},
             specs={'Grip width': 'GripDiameter', 'Spindle length': 'SpindleLength'},
             seat={'Fixing pitch': 'Pitch', 'Mounting hole': 'HoleDiameter'},
             description='Window lever with a square drive spindle and a two-hole oval mounting plate.',
             application='Lay out a rotating handle for a window, panel or enclosure latch mechanism.',
             principle='Set HandleAngle from 0 deg to 90 deg to turn the lever and square spindle '
                       'together in the fixed mounting plate.',
             notes={'HandleAngle':'Clockwise rotation from 0 deg to 90 deg.'},
             keywords=['window hardware', 'espagnolette', 'square drive handle', 'віконна ручка',
                       'віконна фурнітура'], bodies=2)


def wheel(d):
    p = Part(**d, Core='WheelDiameter-2*TreadDepth', Rim='Core-WheelDiameter*0.1',
             Web='Width*0.34',
             Pockets='(Rim-HubDiameter)*0.33', RadialOffset='(Rim+HubDiameter)/4')
    p.cylinder('Wheel rim', 'Core', 'Width', body_name='Hub')
    p.cylinder('Open center', 'Rim', 'Width+2 mm', -1, 'cut')
    p.cylinder('Recessed web', 'Rim', 'Web', '(Width-Web)/2', 'join')
    p.cylinder('Raised boss', 'HubDiameter', 'HubWidth', '(Width-HubWidth)/2', 'join')
    p.cylinder('Axle bore', 'Bore', 'HubWidth+2 mm', '(Width-HubWidth)/2-1 mm', 'cut')
    drill(p, 'Hub', ['RadialOffset', 0, -1], 'Pockets', 'Width+2 mm', 'Web opening')
    p.add('solid.pattern.circular', name='Six openings', features=['Web opening'], axis='Z', count=6)
    p.cylinder('Rubber tread', 'WheelDiameter', 'Width', body_name='Tire')
    p.bore('Width', 'Core', targets=['Tire'])
    polymer(p, ['Tire'], 'Tread rubber', '#30353b', 1.15)
    p.finish('Hub', '#adb8c0', material='Aluminum')
    return p


def floor_lock(d):
    p = Part(**d, Barrel='FootDiameter*0.67', Rod='FootDiameter*0.23', Plate='FootDiameter*0.08',
             Pivot='Stroke/(2*tan(20 deg))', PivotZ='-BodyHeight*0.405-Stroke/2',
             Rubber='FootDiameter*0.15', Pin='FootDiameter*0.115', Cheek='FootDiameter*0.07',
             Side='FootDiameter*0.36', Peg='FootDiameter*0.06')
    angle(p, 'PedalAngle', '20 deg + atan((Extension-Stroke/2)/Pivot)')
    angle(p, 'Tilt', 'max(0 deg,min(40 deg,PedalAngle))-20 deg')
    lengths(p, Travel='Stroke/2+Pivot*tan(Tilt)', AxisZ='PivotZ-Pivot*tan(Tilt)',
            PadTop='-BodyHeight-Travel-2 mm', Seat='PadTop-Plate',
            Eye='FootDiameter*0.105', Wire='FootDiameter*0.023',
            LockX='-Pivot-FootDiameter*0.21*cos(20 deg)', LockZ='PivotZ+FootDiameter*0.21*sin(20 deg)',
            Slide='FootDiameter*(0.45-0.1*max(0,1-(20 deg-Tilt)/(0.05 deg)))')

    box(p, 'Frame', ['-PlateWidth/2','-PlateWidth/2',0], 'PlateWidth','PlateWidth','Plate')
    for i, y in enumerate(['-Pitch/2', 'Pitch/2']):
        pair(p, 'Frame', y, 'Pitch', 'Plate+2 mm', prefix=f'Row {i+1} ')
    round_bar(p, 'Frame', [0,0,'-BodyHeight'], 'Barrel','BodyHeight','Guide sleeve')
    drill(p, 'Frame', [0,0,'-BodyHeight-1 mm'], 'Rod+0.4 mm','BodyHeight+1 mm','Rod guide')
    drill(p, 'Frame', [0,0,'-BodyHeight+Plate'], 'FootDiameter*0.53','BodyHeight-Plate','Spring chamber')
    box(p, 'Frame', ['-Pin*0.55','-Barrel','PivotZ-Stroke/2-Pin*0.6'], 'Pin*1.1','Barrel*2',
        'Stroke+Pin*1.2','Follower windows','cut')
    box(p, 'Frame', ['Barrel/4','-Pin','-BodyHeight+Plate'], 'Barrel','Pin*2',
        'BodyHeight*0.65-Plate','Spring inspection window','cut')
    box(p, 'Frame', ['-Pivot-FootDiameter*0.32','-Pin','PivotZ-Pin'], 'Pivot+FootDiameter*0.03',
        'Pin*2','2*Pin','Pivot support')
    round_bar(p, 'Frame', ['-Pivot','-FootDiameter*0.45','PivotZ'], 'Pin','FootDiameter','Pedal spindle','Y')
    round_bar(p, 'Frame', ['-Pivot','-FootDiameter*0.48','PivotZ'], 'Pin*1.55','FootDiameter*0.03','Keeper','Y')
    box(p, 'Frame', ['-Pivot-FootDiameter*0.32','FootDiameter*0.46','PivotZ-Pin'],
        'FootDiameter*0.42','Cheek','Pin*2.35','Lock housing')
    drill(p, 'Frame', ['LockX','FootDiameter*0.45','LockZ'], 'Peg+0.2 mm','Cheek*1.5','Lock bore','Y')
    round_bar(p, 'Lock pin', ['LockX','Slide','LockZ'], 'Peg','FootDiameter*0.21',axis='Y')
    round_bar(p, 'Lock pin', ['LockX','Slide+FootDiameter*0.21','LockZ'], 'Peg*2','Peg','Pull knob','Y')

    round_bar(p, 'Foot', [0,0,'Seat'], 'FootDiameter','Plate')
    round_bar(p, 'Foot', [0,0,'PadTop'], 'Rod','AxisZ-Eye-PadTop','Plunger')
    round_bar(p, 'Foot', [0,0,'AxisZ-Eye'], 'FootDiameter*0.50','Eye*2','Follower')
    round_bar(p, 'Foot', [0,'-FootDiameter*0.445','AxisZ'], 'Pin','FootDiameter*0.89','Cross pin','Y')
    round_bar(p, 'Pad', [0,0,'Seat-Rubber'], 'FootDiameter','Rubber')
    p.add('solid.coil', name='Return winding', body_name='Return spring', diameter='FootDiameter*0.38',
          section_size='Wire', axis='Z', turns=4, pitch='(AxisZ-Eye+BodyHeight-Plate-Wire-0.1 mm)/4')
    p.add('solid.move', name='Spring seat', bodies=['Return spring'],
          translate=[0,0,'-BodyHeight+Plate+Wire/2+0.05 mm'])

    # The cross pin slides radially in the two slots while the foot stays on the vertical axis.
    box(p, 'Pedal', ['Pivot+FootDiameter*0.75','-FootDiameter/2','-Plate/2'],
        'FootDiameter*0.38','FootDiameter','Plate')
    for i in range(4):
        box(p, 'Pedal', [f'Pivot+FootDiameter*{0.78+i*.09:g}','-FootDiameter*0.46','Plate/2'],
            'Plate*0.36','FootDiameter*0.92','Plate/3',f'Grip rib {i+1}')
    for i, y in enumerate(['Side','-Side-Cheek']):
        box(p, 'Pedal', ['-FootDiameter*0.32',y,'-Pin*1.1'], 'Pivot+FootDiameter*1.12',
            'Cheek','Pin*2.2',f'Lever {i+1}')
    for label,x,diam in [('Pivot',0,'Pin+0.2 mm'),('Catch','-FootDiameter*0.21','Peg+0.3 mm')]:
        drill(p, 'Pedal', [x,'-FootDiameter/2',0],diam,'FootDiameter',label+' hole','Y')
    box(p, 'Pedal', ['Pivot-Pin*0.72','-FootDiameter/2','-Pin/2-0.1 mm'],
        'Pivot/cos(20 deg)-Pivot+Pin*1.44','FootDiameter','Pin+0.2 mm','Pin tracks','cut')
    p.add('solid.move', name='Pedal pivot', bodies=['Pedal'], axis=[0,1,0], angle='Tilt',
          translate=['-Pivot',0,'PivotZ'])
    p.finish('Frame', STEEL)
    p.finish(['Foot','Lock pin','Return spring'], CHROME)
    p.finish('Pedal','#416792')
    polymer(p, ['Pad'], 'Rubber foot', '#282e37', 1.15)
    return p


def beam_clamp(d):
    p = Part(**d, Web='RodDiameter*2', Jaw='Width*0.36', Stand='max(0 mm,min(Opening,FlangeThickness))',
             End='Reach+ScrewDiameter', Head='Stand+Opening+Jaw+2 mm')
    box(p, 'Clamp', ['-Web', '-Width/2', '-Jaw'], 'Web', 'Width', 'Opening+Jaw*2')
    for i, base in enumerate(['-Jaw', 'Opening']):
        box(p, 'Clamp', [0, '-Width/2', base], 'End', 'Width', 'Jaw', f'Jaw {i+1}')
    drill(p, 'Clamp', ['-Web/2', 0, '-Jaw-1 mm'], 'RodDiameter', 'Opening+Jaw*2+2 mm', 'Rod seat')
    drill(p, 'Clamp', ['Reach', 0, 'Opening-1 mm'], 'ScrewDiameter+0.2 mm', 'Jaw+2 mm', 'Clamp seat')
    round_bar(p, 'Screw', ['Reach', 0, 'Stand'], 'ScrewDiameter', 'Head-Stand')
    round_bar(p, 'Screw', ['Reach', 0, 'Head'], 'ScrewDiameter*1.65', 'ScrewDiameter*0.68', 'Head boss')
    box(p, 'Screw', ['Reach-ScrewDiameter*0.62', '-ScrewDiameter/10', 'Head+ScrewDiameter*0.38'],
        'ScrewDiameter*1.24', 'ScrewDiameter/5', 'ScrewDiameter', 'Driver slot', 'cut')
    p.finish('Clamp', '#626f7b')
    p.finish('Screw', CHROME)
    return p


def hitch(d):
    p = Part(**d, Wall='PinDiameter*0.6', Boss='PinDiameter*2.2', Top='PinHeight+Wall',
             Span='Gap+Wall*2', Tail='Span/2+PinDiameter*0.6')
    box(p, 'Clevis', ['-PlateLength/2', '-PlateWidth/2', 0], 'PlateLength', 'PlateWidth', 'Wall')
    for i, y in enumerate(['-PitchY/2', 'PitchY/2']):
        pair(p, 'Clevis', y, 'PitchX', 'Wall+2 mm', prefix=f'Row {i+1} ')
    for i, y in enumerate(['-Span/2', 'Gap/2']):
        box(p, 'Clevis', ['-Boss/2', y, 'Wall'], 'Boss', 'Wall', 'PinHeight', f'Cheek {i+1}')
        round_bar(p, 'Clevis', [0, y, 'Top'], 'Boss', 'Wall', f'Lug {i+1}', 'Y')
    drill(p, 'Clevis', [0, '-Span/2-1 mm', 'Top'], 'PinDiameter+0.25 mm', 'Span+2 mm', 'Pin seat', 'Y')
    round_bar(p, 'Hitch pin', [0, '-Tail', 'Top'], 'PinDiameter', 'Tail+Span/2+0.2 mm', axis='Y')
    round_bar(p, 'Hitch pin', [0, 'Span/2+0.2 mm', 'Top'], 'PinDiameter*1.62', 'PinDiameter/3',
              'Retaining head', 'Y')
    drill(p, 'Hitch pin', [0, '-Tail+PinDiameter*0.28', 'Top-PinDiameter'], 'PinDiameter/4',
          'PinDiameter*2', 'Keeper hole')
    p.finish('Clevis', STEEL)
    p.finish('Hitch pin', '#586471')
    return p


def mobile_frames():
    hardware('framing', 'tread-wheel', 'Rubber tread wheel', wheel,
             'WheelDiameter Width Bore HubWidth TreadDepth HubDiameter',
             [(65, 22, 8, 26, 6, 18.4), (40, 16, 6, 18, 4, 12.4),
              (80, 26, 10, 30, 8, 22.8), (120, 35, 12, 40, 12, 31.2)],
             options={'Outside diameter': 'WheelDiameter', 'Tread width': 'Width', 'Bore': 'Bore'},
             specs={'Tread depth': 'TreadDepth', 'Hub material': 'Aluminum'},
             seat={'Hub width': 'HubWidth', 'Hub diameter': 'HubDiameter'},
             description='Unbracketed wheel with a separate rubber tire and a recessed six-hole hub.',
             application='Check axle spacing and side clearance on a small cart or wheeled robot.',
             principle='The hub projects equally on both sides of the tread. Bore gives the axle seat diameter.',
             keywords=['robot wheel', 'cart wheel', 'rubber wheel', 'колесо', 'колесо робота', 'гумове колесо'],
             bodies=2)
    hardware('framing', 'floor-lock', 'Pedal floor lock', floor_lock,
             'FootDiameter BodyHeight Stroke Extension PlateWidth Pitch HoleDiameter',
             [(55, 70, 22, 15, 68, 50, 6.6), (40, 50, 15, 10, 52, 38, 5.5),
              (70, 95, 30, 20, 86, 64, 8.5), (85, 125, 40, 28, 100, 75, 10.5)],
             options={'Foot diameter': 'FootDiameter', 'Guide length': 'BodyHeight', 'Stroke': 'Stroke'},
             specs={'Extension': 'Extension', 'Overall height': lambda d: mm(
                 d['BodyHeight']+d['Extension']+2+.31*d['FootDiameter'])},
             seat={'Square plate': 'PlateWidth', 'Square hole pitch': 'Pitch', 'Fixing hole': 'HoleDiameter'},
             description='Pedal-operated stabilizer with a guided plunger, return spring, locking pin and rubber foot.',
             application='Match the foot position to caster height and check room to reach the pedal.',
             principle='Set PedalAngle from 0 deg to 40 deg to lower the foot. The slotted lever drives '
                       'the cross pin and compresses the spring. The locking pin engages at full travel. '
                       'The initial angle follows Extension until you replace the PedalAngle expression.',
             keywords=['cart stabilizer', 'floor brake', 'leveling foot', 'підлоговий стопор', 'опора візка'],
             notes={'PedalAngle': '0 deg retracts the foot. 40 deg lowers it and engages the pin.',
                    'Extension': 'Initial foot position used by the default PedalAngle expression.'},
             bodies=6, source='Assembly')
    hardware('framing', 'beam-clamp', 'Threaded rod beam clamp', beam_clamp,
             'RodDiameter ScrewDiameter Width Opening Reach FlangeThickness',
             [(8, 10, 24, 18, 17, 10), (6, 8, 20, 14, 12, 7), (10, 12, 30, 24, 21, 14), (12, 16, 36, 30, 28, 18)],
             options={'Rod diameter': 'RodDiameter', 'Jaw opening': 'Opening', 'Reach': 'Reach'},
             specs={'Clamp width': 'Width', 'Screw diameter': 'ScrewDiameter'},
             seat={'Flange thickness': 'FlangeThickness', 'Rod to screw': lambda d: mm(d['Reach']+d['RodDiameter'])},
             description='C-shaped clamp with a separate clamping screw and a full-length rod socket in the spine.',
             application='Locate a fixture rod beside the edge of a machine-frame flange.',
             principle='FlangeThickness sets the distance from the lower jaw to the screw tip. Threaded seats '
                       'are shown as plain cylindrical envelopes.',
             keywords=['beam flange', 'strut clamp', 'beam hanger', 'балковий затискач', 'струбцина', 'затискач балки'],
             bodies=2)
    hardware('framing', 'clevis-hitch', 'Plate clevis hitch', hitch,
             'PinDiameter Gap PinHeight PlateLength PlateWidth PitchX PitchY HoleDiameter',
             [(10, 18, 25, 65, 50, 48, 34, 6.6), (6, 10, 16, 42, 32, 30, 22, 4.5),
              (12, 22, 32, 78, 62, 58, 42, 8.5), (16, 28, 40, 100, 80, 76, 56, 10.5)],
             options={'Pin diameter': 'PinDiameter', 'Jaw gap': 'Gap', 'Pin height': 'PinHeight'},
             specs={'Plate length': 'PlateLength', 'Plate width': 'PlateWidth',
                    'Plate thickness': lambda d: mm(.6*d['PinDiameter'])},
             seat={'Pitch X': 'PitchX', 'Pitch Y': 'PitchY', 'Mounting hole': 'HoleDiameter',
                   'Keeper hole': lambda d: mm(.25*d['PinDiameter'])},
             description='Four-hole base with two parallel lugs and a removable cross-drilled pin.',
             application='Lay out the articulated connection between a cart frame and a mating link.',
             principle='PinHeight is measured from the top of the plate to the pivot axis. Leave clearance '
                       'for withdrawing the pin along Y.',
             keywords=['hitch', 'drawbar', 'clevis bracket', 'fork joint', 'зчіпка', 'вилка', 'причіпний пристрій'],
             bodies=2)


if __name__ == '__main__':
    panels()
    closures()
    fixtures()
    articulated()
    mobile_frames()

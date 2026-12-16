"""Parametric extrusion and machine mounts. Run machine_fittings.py [slug ...]."""
import json
import subprocess
import sys
from math import isclose

from component import build
from enclosure_parts import box, drill
from hardware import hexagon, mm, profile
from motion import CHROME, CLI, ROOT, STEEL, Part, run
from threaded_parts import designation, thread

GROUP = 'cnc/fittings'


def eccentric(d):
    p = Part(**d)
    p.steps.extend(hexagon('Wrench flats', 'AcrossFlats'))
    p.add('solid.extrude', name='Spacing shoulder', distance='Length', body_name='Eccentric')
    p.cylinder('Locating journal', 'Journal', 'PilotLength', '-PilotLength', 'join')
    drill(p, 'Eccentric', ['Offset', 0, '-PilotLength - 1 mm'], 'Bore',
          'Length + PilotLength + 2 mm', 'Offset axle')
    p.finish('Eccentric', CHROME, material='Stainless Steel')
    return p


def hammer(d):
    p = Part(**d, FlatWidth='SlotWidth - 0.3 mm')
    # A round shoulder with two milled sides can pass through the slot edge-on
    # and turn through 90 degrees without sweeping the corners of a rectangle.
    p.steps.extend(profile('Tapered head', [
        [0, 'HeadDepth'], ['EndDiameter/2', 'HeadDepth'], ['HeadDiameter/2', 'Land'],
        ['HeadDiameter/2', 0], ['FlatWidth/2', 0], ['FlatWidth/2', '-Neck'], [0, '-Neck']]))
    p.add('solid.revolve', name='Shoulder and neck', axis='Z', body_name='Hammer nut')
    for y, side in [('FlatWidth/2', 'Near'), ('-FlatWidth/2 - HeadDiameter', 'Far')]:
        box(p, 'Hammer nut', ['-HeadDiameter', y, '-HeadDepth - 1 mm'],
            '2*HeadDiameter', 'HeadDiameter', 'HeadDepth + 1 mm', side + ' flat', 'cut')
    drill(p, 'Hammer nut', [0, 0, '-HeadDepth - 1 mm'], 'Nominal',
          'HeadDepth + Neck + 2 mm', 'Through bore')
    thread(p, d['Nominal'], -d['HeadDepth']/2)
    p.finish('Hammer nut', STEEL)
    return p


def gusset(d):
    p = Part(**d)
    box(p, 'Angle', [0, '-Width/2', 0], 'Leg', 'Width', 'Wall')
    box(p, 'Angle', [0, '-Width/2', 'Wall'], 'Wall', 'Width', 'Leg - Wall', 'Upright')
    for y, side in [('-Width/2', 'First'), ('Width/2 - Rib', 'Second')]:
        p.add('sketch.create', name=side + ' web', plane='XZ', offset=y)
        p.add('sketch.line', closed=True, infer=False, points=[
            ['Wall', '-Wall'], ['Leg', '-Wall'], ['Wall', '-Leg']])
        p.add('sketch.finish')
        p.add('solid.extrude', name=side + ' side rib', distance='Rib', operation='join')
    drill(p, 'Angle', ['Center', 0, -1], 'Clearance', 'Wall + 2 mm', 'Foot clearance')
    drill(p, 'Angle', [-1, 0, 'Center'], 'Clearance', 'Wall + 2 mm', 'Upright clearance', 'X')
    p.finish('Angle', '#c5ccd4', material='Aluminum')
    return p


def spindle(d):
    p = Part(**d, Outer='Bore + 2*Wall', Reach='Outer/2 + Foot - Wall/2',
             Width='MountPitch + 2*Edge', BoltLine='Outer/2 + Bolt',
             EarTop='BoltLine + 1.3*Bolt', BoltClearance='Bolt * 1.1',
             ScrewLength='floor((EarSpan-2 mm)/(5 mm))*5 mm',
             ScrewHead='1.5*Bolt+1 mm', KeySize='Bolt-1 mm')
    p.cylinder('Collar', 'Outer', 'Height', body_name='Clamp')
    box(p, 'Clamp', ['-Width/2', '-Reach', 0], 'Width', 'Foot', 'Height', 'Flat mounting base')
    box(p, 'Clamp', ['-EarSpan/2', 'Bore/2', 0], 'EarSpan', 'EarTop - Bore/2', 'Height', 'Clamp ears')
    p.bore('Height')
    box(p, 'Clamp', ['-Gap/2', 0, -1], 'Gap', 'EarTop + 1 mm', 'Height + 2 mm', 'Radial split', 'cut')
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        for level, row in [('-', 'low'), ('+', 'high')]:
            drill(p, 'Clamp', [sign + 'MountPitch/2', '-Reach - 1 mm', 'Height/2 ' + level + ' RowPitch/2'],
                  'MountHole', 'Foot + 2 mm', side + ' ' + row + ' clearance', 'Y')
    drill(p, 'Clamp', [0, 'BoltLine', 'Height/2'], 'BoltClearance', 'EarSpan/2 + 1 mm',
          'Pinch bolt clearance', 'X')
    drill(p, 'Clamp', ['-EarSpan/2 - 1 mm', 'BoltLine', 'Height/2'], 'Bolt',
          'EarSpan/2 + 1 mm', 'Tapped ear bore', 'X')
    bolt_y = d['Bore']/2 + d['Wall'] + d['Bolt']
    p.add('solid.thread', name='Pinch bolt thread', modeled=True, tip='both',
          face=[-d['EarSpan']/4, bolt_y + d['Bolt']/2, d['Height']/2])
    p.finish('Clamp', '#a7b5c6', material='Aluminum')
    p.add('solid.cylinder',name='Pinch shank',body_name='Pinch screw',axis='X',
          base=['EarSpan/2-ScrewLength','BoltLine','Height/2'],diameter='Bolt',height='ScrewLength')
    p.add('solid.cylinder',name='Socket head',targets=['Pinch screw'],operation='join',axis='X',
          base=['EarSpan/2','BoltLine','Height/2'],diameter='ScrewHead',height='Bolt')
    p.steps.extend(profile('Hex key',[
        [f'BoltLine+({y})*KeySize/sqrt(3)',f'Height/2+({z})*KeySize/2']
        for y,z in [(1,0),(.5,1),(-.5,1),(-1,0),(-.5,-1),(.5,-1)]
    ],'YZ','EarSpan/2+Bolt/2'))
    p.add('solid.extrude',name='Hex recess',operation='cut',targets=['Pinch screw'],distance='Bolt')
    p.add('solid.thread',name='Screw thread',modeled=True,tip='start',
          face=[d['Gap']/4,bolt_y+d['Bolt']/2,d['Height']/2])
    p.finish('Pinch screw','#3f4958')
    return p


def motor(d):
    p = Part(**d, Height='AxisHeight + Width/2', SlotSpan='SlotLength - SlotWidth',
             FootCenter='(Depth + Wall)/2')
    box(p, 'Bracket', ['-Width/2', 0, 0], 'Width', 'Depth', 'Wall')
    box(p, 'Bracket', ['-Width/2', 0, 'Wall'], 'Width', 'Wall', 'Height - Wall', 'Motor face')
    drill(p, 'Bracket', [0, -1, 'AxisHeight'], 'Pilot', 'Wall + 2 mm', 'Motor pilot', 'Y')
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        for level, row in [('-', 'low'), ('+', 'high')]:
            drill(p, 'Bracket', [sign + 'Pitch/2', -1, 'AxisHeight ' + level + ' Pitch/2'],
                  'MotorHole', 'Wall + 2 mm', side + ' ' + row + ' motor fixing', 'Y')
            drill(p, 'Bracket', [sign + 'FootPitch/2', 'FootCenter ' + level + ' SlotSpan/2', -1],
                  'SlotWidth', 'Wall + 2 mm', side + ' ' + row + ' slot end')
        box(p, 'Bracket', [sign + 'FootPitch/2 - SlotWidth/2', 'FootCenter - SlotSpan/2', -1],
            'SlotWidth', 'SlotSpan', 'Wall + 2 mm', side + ' adjustment slot', 'cut')
    p.finish('Bracket', '#536478')
    return p


def check_engagement(path, d):
    # The shared run() helper rejects even native, intentional thread contact.
    # Require exactly one screw engagement and reject every other contact.
    query = json.dumps({'commands':[dict(command='inspect.interference',params={})]})
    result, = json.loads(subprocess.check_output([CLI,'run','-','--in',path,'--results'],
                                               input=query,text=True))
    assert not any(result[k] for k in ('unchecked','pairs_not_checked','budget_exceeded','truncated')), path
    designation = f"M{d['Bolt']}"
    assert all(hit['intent']==f'intended: thread engagement ({designation})'
               for hit in result['interferences']), result
    joint, = result['thread_engagements']
    engagement = (d['EarSpan']-2)//5*5 - (d['EarSpan']+d['Gap'])/2
    assert joint['designation']==designation and isclose(joint['engagement_length_mm'],engagement,abs_tol=.001), joint


def check(slug, rows):
    folder = ROOT.parent / GROUP / slug
    for path in [folder / 'model.sc', *sorted((folder / 'variants').glob('*.sc'))]:
        p = Part()
        p.add('config.table')
        p.add('inspect.measure')
        p.add('model.threads')
        table, result, threads = run(p.steps, '--in', path)
        d = rows[next(i for i, row in enumerate(table['rows']) if row['name'] == table['active'])]
        if slug == 'spindle-clamp':
            body = next(b for b in result['bodies'] if b['name']=='Clamp')
            screw = next(b for b in result['bodies'] if b['name']=='Pinch screw')
            assert isclose(screw['bbox']['max'][0],d['EarSpan']/2+d['Bolt'],abs_tol=.001)
            check_engagement(path,d)
        else:
            body, = result['bodies']
        box = body['bbox']
        if slug == 'eccentric-spacer':
            assert d['Journal'] > d['Bore'] + 2*d['Offset']
            dims = [d['AcrossFlats']*2/3**.5, d['AcrossFlats'], d['Length'] + d['PilotLength']]
        elif slug == 'hammer-nut':
            slot = d['SlotWidth']
            assert d['Nominal'] < slot - .3 < d['HeadDiameter']
            # Width of the slot at each head section, from machine_rails.rail.
            # The circular envelope must clear the walls throughout the turn.
            lip, depth, width = (2, 6, 11.2) if slot == 6 else (3, 9, 15.6)
            assert d['Neck'] < lip and d['HeadDepth'] + lip < depth
            for z, diameter in [(d['Land'], d['HeadDiameter']), (d['HeadDepth'], d['EndDiameter'])]:
                fraction = max(0, (z - lip/2)/(depth - 1.5*lip))
                assert diameter < width + (.92*depth - width)*fraction
            dims = [d['HeadDiameter'], slot - .3, d['HeadDepth'] + d['Neck']]
        elif slug == 'profile-gusset':
            dims = [d['Leg'], d['Width'], d['Leg']]
            assert d['Wall'] + d['Clearance']/2 < d['Center'] < d['Leg'] - d['Clearance']/2
        elif slug == 'spindle-clamp':
            assert (d['MountPitch'] - d['Bore'])/2 > d['Wall'] + d['MountHole']
            dims = [d['MountPitch'] + 2*d['Edge'],
                    d['Bore'] + 1.5*d['Wall'] + d['Foot'] + 2.3*d['Bolt'], d['Height']]
        else:
            dims = [d['Width'], d['Depth'], d['AxisHeight'] + d['Width']/2]
            assert d['Pitch'] + d['MotorHole'] < d['Width']
            assert d['Pilot'] + d['MotorHole'] < 2**.5*d['Pitch']
            assert d['SlotLength'] + d['Wall'] < d['Depth']
        for a, b, dim in zip(box['min'], box['max'], dims):
            assert isclose(b-a, dim, abs_tol=.001), (path, box, dims)
        if slug in ('hammer-nut', 'spindle-clamp'):
            t, = [t for t in threads['threads'] if t['internal']]
            if slug == 'spindle-clamp':
                screw, = [t for t in threads['threads'] if not t['internal']]
                assert screw['designation'] == t['designation']
            major = d.get('Nominal') or d['Bolt']
            extent = dims[2] if slug == 'hammer-nut' else (d['EarSpan'] - d['Gap'])/2
            assert t['internal'] and t['designation'] == f'M{major:g}', path
            assert isclose(t['end'] - t['start'], extent, abs_tol=.001), path


def fitting(slug, name, make, fields, rows, **data):
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    rows = [dict(zip(fields.split(), row, strict=True)) for row in rows]
    build(GROUP, slug, name, make, rows, **data)
    check(slug, rows)


if __name__ == '__main__':
    fitting('eccentric-spacer', 'V-wheel eccentric spacer', eccentric,
            'Bore AcrossFlats Length Journal PilotLength Offset',
            [(5.1, 8, 6, 6.35, 2.5, .4), (5.1, 8, 6.35, 6.35, 2.5, .4), (5.1, 8, 10, 6.35, 2.5, .4)],
            options={'Axle bore': 'Bore', 'Length': 'Length'},
            specs={'Material': 'Stainless steel', 'Across flats': 'AcrossFlats', 'Offset': 'Offset'},
            seat={'Journal diameter': 'Journal', 'Pilot length': 'PilotLength',
                  'Full travel': lambda d: mm(2*d['Offset'])},
            notes={'Length': 'Spacing between the plate and wheel. Excludes the pilot.',
                   'Offset': 'Axle displacement from the journal center. Keep Bore + 2 * Offset below Journal.'},
            description='A hexagonal wheel spacer with an eccentric M5 clearance bore and a round pilot.',
            application='Adjust V-wheel engagement on a printer gantry or router axis.',
            principle='The journal locates in the carriage plate. Turning the hex moves the wheel center through twice Offset.',
            keywords=['V-slot', 'V roller', 'eccentric nut', 'M5', 'ексцентрик', 'ексцентрикова втулка', 'ролик'])
    fitting('hammer-nut', 'Drop-in hammer nut', hammer,
            'Nominal SlotWidth HeadDiameter Land EndDiameter HeadDepth Neck',
            [(5, 6, 10.4, .9, 6.5, 3.1, 1.4), (4, 6, 10.4, .9, 6.5, 3.1, 1.4),
             (6, 8, 14.5, 1.6, 8.6, 5, 2.3), (5, 8, 14.5, 1.6, 8.6, 5, 2.3)],
            options={'Thread': designation, 'Slot width': 'SlotWidth'},
            specs={'Material': 'Steel', 'Head diameter': 'HeadDiameter', 'Head depth': 'HeadDepth'},
            seat={'Insertion width': lambda d: mm(d['SlotWidth'] - .3), 'Neck height': 'Neck'},
            notes={'SlotWidth': 'Nominal opening. The two milled flats allow 0.3 mm total clearance.',
                   'Land': 'Depth of the full shoulder diameter before tapering into the slot.'},
            description='A threaded hammer head with parallel flats and a tapered underside.',
            application='Add a fixing between existing end plates on a slotted extrusion.',
            principle='The narrow flats pass through the slot. Rotate the nut one quarter turn so the wide shoulder rests behind the lips.',
            keywords=['2020', '3030', 'T-slot', 'hammer head', 'twist-in', 'пазова гайка', 'молоткова гайка'])
    fitting('profile-gusset', '90° extrusion gusset', gusset,
            'Leg Width Wall Rib Center Clearance',
            [(20, 18, 3, 2, 13, 5.5), (30, 28, 4, 3, 18, 6.6)],
            options={'Profile': lambda d: f"{d['Leg']}×{d['Leg']}", 'Leg': 'Leg'},
            specs={'Material': 'Aluminum', 'Width': 'Width', 'Wall thickness': 'Wall', 'Rib': 'Rib'},
            seat={'Hole diameter': 'Clearance', 'Center from heel': 'Center'},
            notes={'Center': 'Hole center from the outside heel along each leg.'},
            description='A right-angle bracket with two outer triangular webs and a centered hole through each leg.',
            application='Join two perpendicular T-slot profiles in a printer or CNC frame.',
            principle='Leg follows the nominal profile size. The gap between webs leaves room for the fastener heads.',
            keywords=['2020', '3030', 'T-slot', 'corner bracket', 'кутник', 'косинка', 'кутовий з’єднувач'])
    fitting('spindle-clamp', 'Split spindle clamp', spindle,
            'Bore Wall Height Foot MountPitch RowPitch MountHole Edge Bolt Gap EarSpan',
            [(65, 9, 30, 12, 101, 16, 6.6, 9, 6, 2.5, 28),
             (52, 8, 24, 10, 84, 12, 5.5, 8, 5, 2, 24),
             (80, 10, 34, 14, 120, 18, 6.6, 10, 6, 3, 32)],
            options={'Bore': 'Bore', 'Band height': 'Height'},
            source='Assembly',bodies=2,
            specs={'Material': 'Aluminum and steel', 'Wall': 'Wall', 'Split gap': 'Gap',
                   'Pinch bolt': lambda d: f"M{d['Bolt']} × {(d['EarSpan']-2)//5*5} mm",
                   'Hex key': lambda d: mm(d['Bolt']-1)},
            seat={'Hole diameter': 'MountHole', 'Hole spacing': 'MountPitch', 'Row spacing': 'RowPitch',
                  'Axis from base': lambda d: mm((d['Bore'] + d['Wall'])/2 + d['Foot'])},
            notes={'Bore': 'Unclamped spindle diameter. Leave space on each side for both mounting rows.',
                   'Gap': 'Radial split between the two clamping ears.',
                   'Bolt': 'Pinch screw nominal diameter. One ear is tapped, the opposite ear has clearance.'},
            description='A split circular clamp with four rear mounting holes and a removable steel socket head screw across the ears.',
            application='Check spindle position and carriage clearance on the Z axis of a CNC router.',
            principle='Bore locates the spindle. The screw seats against the clearance ear and threads into the other. Hide Pinch screw to inspect both holes. EarSpan sets the default screw length in 5 mm increments.',
            keywords=['CNC', 'router', 'spindle mount', 'motor holder', 'шпиндель', 'кріплення шпинделя', 'хомут'])
    fitting('stepper-bracket', 'Stepper motor bracket', motor,
            'Width Depth AxisHeight Wall Pilot Pitch MotorHole FootPitch SlotLength SlotWidth',
            [(46, 46, 28, 3, 22.3, 31, 3.5, 30, 25, 5.5),
             (62, 60, 36, 4, 38.5, 47.14, 5.5, 44, 32, 6.6),
             (32, 32, 19, 2, 22.3, 23, 2.9, 20, 16, 4.5),
             (38, 38, 23, 2.5, 22.3, 26, 3.5, 24, 20, 4.5)],
            options={'Motor': lambda d: 'NEMA ' + str({23:11, 26:14, 31:17, 47.14:23}[d['Pitch']]),
                     'Hole pitch': 'Pitch'},
            specs={'Material': 'Steel', 'Width': 'Width', 'Depth': 'Depth', 'Thickness': 'Wall'},
            seat={'Pilot clearance': 'Pilot', 'Motor fixing hole': 'MotorHole', 'Axis height': 'AxisHeight',
                  'Base hole spacing': 'FootPitch', 'Slot width': 'SlotWidth', 'Slot length': 'SlotLength'},
            notes={'Pitch': 'Center distance of adjacent motor fixing holes.',
                   'AxisHeight': 'Motor center from the underside of the base.',
                   'SlotLength': 'Total length of each rounded mounting slot.'},
            description='A motor angle with a central register opening, four mounting holes and two rounded adjustment slots.',
            application='Position a belt or screw drive on a printer, small mill or positioning stage.',
            principle='The motor mounts outside the upright. Move the base along its slots to adjust the drive position.',
            keywords=['stepper mount', 'NEMA', '3D printer', 'CNC', 'кронштейн', 'кроковий двигун'])

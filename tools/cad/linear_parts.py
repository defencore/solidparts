"""Build linear motion parts, Acme screws and guide rollers in SolidCraft."""
import sys

from component import build
from hardware import mm, profile
from motion import BRONZE, CHROME, STEEL, Part
from special_bearings import polymer


def linear_shaft(d):
    p = Part(**d)
    p.cylinder('Ground journal', 'Diameter', 'Length', body_name='Guide shaft')
    p.chamfer('Lead-ins', [(d['Diameter'], 0), (d['Diameter'], d['Length'])], 'Diameter / 22')
    for end, z in [('First', -1), ('Last', 'Length - PilotDepth')]:
        p.cylinder(end + ' pilot', 'PilotDiameter', 'PilotDepth + 1 mm', z, 'cut')
    p.finish('Guide shaft', CHROME, .19)
    return p


def bearing_block(d):
    # Leave two thirds of the material outside the hole flat for a screw head.
    p = Part(**d, Along='Length * 0.7', Across='Width * 0.74',
             Bevel='min(Height / 7, (Width - Across - MountHole) / 6)')
    # The mounting face is at +Y. Four transverse bores pass beside the sleeve.
    p.add('sketch.create', name='Carriage section', plane='XY')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['-Width/2', 'Height/2'], ['Width/2', 'Height/2'], ['Width/2', 'Bevel-Height/2'],
        ['Width/2-Bevel', '-Height/2'], ['Bevel-Width/2', '-Height/2'], ['-Width/2', 'Bevel-Height/2']])
    p.add('sketch.finish')
    p.add('solid.extrude', name='Block blank', operation='new', distance='Length', body_name='Block')
    p.bore('Length', 'SleeveDiameter')
    p.add('solid.cylinder', name='Mounting hole', base=['-Across/2', '-Height/2-1 mm', '(Length-Along)/2'],
          axis='Y', height='Height+2 mm', diameter='MountHole', operation='cut')
    p.add('solid.pattern.rectangular', name='Four clearances', features=['Mounting hole'],
          dir1=[1, 0, 0], spacing1='Across', count1=2, dir2=[0, 0, 1], spacing2='Along', count2=2)
    p.finish('Block', STEEL, material='Aluminum')
    p.cylinder('Bearing stock', 'SleeveDiameter', 'Length - 1 mm', .5, body_name='Bearing')
    p.bore('Length', targets=['Bearing'])
    p.finish('Bearing', BRONZE)
    return p


def pin_eye(p, body, center):
    for label, op, size, width in [
            (' eye', 'join', '2 * PinBore', 'EyeWidth'),
            (' pin hole', 'cut', 'PinBore', 'EyeWidth + 2 mm')]:
        p.add('solid.cylinder', name=body + label, base=[f'-({width})/2', 0, center], axis='X',
              height=width, diameter=size, operation=op, targets=[body])


def actuator(d):
    p = Part(**d, Length='Stroke + BarrelDiameter * 2', EyeWidth='RodDiameter * 1.15',
             Travel='min(Stroke, max(0 mm, Extension))', End='Length + Travel',
             PinSpacing='End + 3 * PinBore')
    p.cylinder('Cylinder', 'BarrelDiameter', 'Length', body_name='Barrel')
    p.cylinder('Gland seat', '1.1 * BarrelDiameter', 'BarrelDiameter / 5',
               'Length - BarrelDiameter / 5', 'join')
    p.cylinder('Rear boss', 'RodDiameter', 'PinBore * 1.5', '-PinBore * 1.5', 'join')
    pin_eye(p, 'Barrel', '-PinBore * 1.5')
    p.cylinder('Rod clearance', 'RodDiameter + 0.1 mm', 'Stroke + RodDiameter + 1 mm',
               'Length - Stroke - RodDiameter', 'cut')
    p.finish('Barrel', '#52677e', material='Aluminum')
    p.cylinder('Sliding shaft', 'RodDiameter', 'Stroke + RodDiameter/2 + PinBore*1.5',
               'End - Stroke - RodDiameter/2', body_name='Rod')
    pin_eye(p, 'Rod', 'End + PinBore * 1.5')
    p.finish('Rod', CHROME)
    return p


def absorber(d):
    p = Part(**d, Travel='min(Stroke, max(0 mm, Compression))', End='Length + Stroke - Travel',
             BoltCircle='(Flange + Diameter) / 2', Land='Diameter / 5')
    p.cylinder('Damper case', 'Diameter', 'Length', body_name='Case')
    p.cylinder('Mounting flange', 'Flange', 'Land', 'Length - 2*Land', 'join')
    p.add('solid.cylinder', name='Bolt opening', operation='cut', diameter='Hole',
          height='Length+2 mm', base=['BoltCircle/2', 0, -1])
    p.add('solid.pattern.circular', name='Four flange holes', features=['Bolt opening'], axis='Z', count=4)
    p.cylinder('Plunger pocket', 'RodDiameter + 0.1 mm', 'Stroke + Diameter + 1 mm',
               'Length - Stroke - Diameter', 'cut')
    p.finish('Case', '#475265')
    p.cylinder('Sliding rod', 'RodDiameter', 'Stroke + Diameter/2', 'End - Stroke - Diameter/2',
               body_name='Plunger')
    p.finish('Plunger', CHROME)
    p.cylinder('Impact pad', 'Diameter * 0.82', 'Land', 'End', body_name='Bumper')
    polymer(p, ['Bumper'], 'Elastic pad', '#c26b24', 1.2)
    return p


def rod_end(d):
    p = Part(**d, EyeWidth='BallWidth * 0.8', Socket='EyeDiameter * 0.5',
             Depth='Reach - EyeDiameter * 0.6', Sphere='Bore * 1.75')
    p.cylinder('Outer eye', 'EyeDiameter', 'EyeWidth', '-EyeWidth/2', body_name='Housing')
    p.add('solid.cylinder', name='Axial socket', operation='join', axis='X', diameter='Socket',
          base=['-Reach', 0, 0], height='Reach - EyeDiameter * 0.39')
    p.add('solid.cylinder', name='Link pilot bore', operation='cut', axis='X', diameter='Pilot',
          base=['-Reach - 1 mm', 0, 0], height='Depth + 1 mm')
    p.add('solid.sphere', name='Concave seat', operation='cut', diameter='Sphere + 0.1 mm',
          center=[0, 0, 0])
    p.finish('Housing', STEEL)
    p.cylinder('Ball blank', 'Sphere + 1 mm', 'BallWidth', '-BallWidth/2', body_name='Ball')
    p.add('solid.sphere', name='Bearing surface', operation='intersect', diameter='Sphere',
          center=[0, 0, 0], targets=['Ball'])
    p.cylinder('Pivot pin bore', 'Bore', 'BallWidth + 2 mm', '-BallWidth/2-1 mm', 'cut', targets=['Ball'])
    p.finish('Ball', CHROME, .19)
    return p


def track_roller(d):
    p = Part(**d, Hub='Bore + (Outside - Bore)/3', Groove='Width / 4', Edge='Width / 16')
    p.cylinder('Inner race', 'Hub', 'Width', body_name='Hub')
    p.bore('Width')
    p.finish('Hub', CHROME)
    p.steps.extend(profile('V section', [
        ['Hub/2 + 0.03 mm', '-Edge'], ['Outside/2-Edge', '-Edge'], ['Outside/2', '-2*Edge'],
        ['Outside/2', 'Groove-Width/2'], ['Outside/2-Groove', '-Width/2'],
        ['Outside/2', '-Width/2-Groove'], ['Outside/2', '2*Edge-Width'],
        ['Outside/2-Edge', 'Edge-Width'], ['Hub/2 + 0.03 mm', 'Edge-Width']]))
    p.add('solid.revolve', name='Grooved race', axis='Z', operation='new', body_name='Track')
    p.finish('Track', '#506278')
    return p


def drive_roller(d):
    p = Part(**d, Core='Outside - 2 * Tread')
    p.cylinder('Roller hub', 'Core', 'Width', body_name='Hub')
    p.bore('Width')
    p.add('solid.box', name='Keyway', operation='cut', length='Bore/2+KeyDepth', width='KeyWidth',
          height='Width+2 mm', corner=[0, '-KeyWidth/2', -1])
    p.finish('Hub', CHROME, material='Aluminum')
    p.cylinder('Outer tire', 'Outside', 'Width', body_name='Tire')
    p.bore('Width', 'Core', targets=['Tire'])
    polymer(p, ['Tire'], 'Rubber tread', '#313947', 1.12)
    return p


def trapezoid(p, angle, nut=False):
    # At the pitch cylinder the tooth and space are equally wide. Carry the
    # flank below the root for a sound join, or above the crest for the tap.
    root = 'Major / 2 - Pitch * 0.54'
    crest = 'Major / 2 + Pitch * 0.02' if nut else 'Major / 2'
    half = 'Pitch * 0.265' if nut else 'Pitch * 0.25'
    start = 'Pitch * 0.6' if nut else '-Pitch * 0.4'
    points = []
    for radius, sign in [(root, '+'), (crest, '+'), (crest, '-'), (root, '-')]:
        width = f'{half} + (Major/2 - Pitch/4 - ({radius})) * tan({angle/2:g} deg)'
        points.append([radius, f'{start} {sign} ({width})'])
    p.steps.extend(profile('Trapezoid', points))
    p.add('solid.coil', name=f'Right-hand {angle}° thread', sketch='Trapezoid',
          height='Length + Pitch * 1.2' if nut else 'Length - Pitch * 0.8',
          pitch='Pitch', axis='Z', operation='cut' if nut else 'join')
    p.add('browser.visibility', items=['Trapezoid'], visible=False)


def lead_screw(d, angle):
    p = Part(**d, Minor='Major - Pitch')
    p.cylinder('Minor diameter', 'Minor', 'Length', body_name='Lead screw')
    trapezoid(p, angle)
    p.finish('Lead screw', CHROME)
    return p


def flange_nut(d, angle):
    p = Part(**d, Pilot='Major - Pitch * 0.96', BoltCircle='(Flange + Hub) / 2')
    p.cylinder('Mounting flange', 'Flange', 'Thickness', body_name='Travel nut')
    p.cylinder('Raised pilot', 'Hub', 'Length - Thickness', 'Thickness', 'join')
    p.chamfer('Edge breaks', [(d['Flange'], 0), (d['Hub'], d['Length'])], 'Thickness/12')
    p.add('solid.cylinder', name='Clearance hole', base=['BoltCircle/2', 0, -1],
          diameter='Hole', height='Thickness + 2 mm', operation='cut')
    p.add('solid.pattern.circular', name='Four holes', features=['Clearance hole'], axis='Z', count=4)
    p.bore('Length', 'Pilot')
    trapezoid(p, angle, nut=True)
    p.finish('Travel nut', BRONZE)
    return p


ACME = {
    12.7: ('1/2-10', 2.54, 22, 40, 6, 4.5),
    6.35: ('1/4-16', 1.5875, 12, 24, 3, 3.4),
    9.525: ('3/8-12', 25.4/12, 17, 32, 4, 3.4),
    15.875: ('5/8-8', 3.175, 26, 48, 8, 5.5),
}
TR = {
    8: ('Tr8×2', 2, 12, 24, 3.5, 3.4),
    6: ('Tr6×1', 1, 10, 21, 3, 3.2),
    10: ('Tr10×2', 2, 16, 30, 5, 4.3),
    12: ('Tr12×3', 3, 20, 36, 6, 4.5),
}


def screw_set(slug, series, angle, label):
    nut = slug.endswith('-nut')
    make = flange_nut if nut else lead_screw
    rows = []
    for major, (_, pitch, hub, flange, thickness, hole) in series.items():
        if nut:
            rows.append(dict(Major=major, Pitch=pitch, Length=hub, Hub=hub, Flange=flange,
                             Thickness=thickness, Hole=hole))
        else:
            rows.append(dict(Major=major, Pitch=pitch, Length=round(26*pitch, 1)))
    options = {'Thread': lambda d: series[d['Major']][0], 'Length': 'Length'}
    specs = {'Major diameter': 'Major', 'Lead per turn': 'Pitch', 'Included angle': f'{angle}°',
             'Material': 'Bronze' if nut else 'Steel'}
    shared = dict(standard=label, options=options, specs=specs,
                  notes={'Major': 'Basic major diameter of the matching lead screw.',
                         'Pitch': 'Single start. The carriage advances by one pitch per revolution.'})
    geometry = (f'The modeled {angle}° thread is right-handed with one start. Match Major and Pitch '
                'on both parts. The basic thread profile and clearances are for layout only.')
    if nut:
        build('motion/lead-screws', slug, label + ' flanged nut', lambda d: make(d, angle), rows,
              description='Bronze travel nut with a cylindrical locating pilot and four flange holes.',
              application='Use the pilot to center the nut on a carriage and the flange to transfer thrust.',
              principle=geometry + ' Set Hub and Flange together to leave room for the four bolts.',
              keywords=['lead screw nut', 'travel nut', 'trapezoidal nut', 'гайка ходового гвинта',
                        'трапецеїдальна гайка', 'фланцева гайка'],
              seat={'Pilot diameter': 'Hub', 'Flange diameter': 'Flange', 'Flange thickness': 'Thickness',
                    'Bolt circle': lambda d: mm((d['Flange']+d['Hub'])/2), 'Hole diameter': 'Hole'}, **shared)
    else:
        build('motion/lead-screws', slug, label + ' lead screw', lambda d: make(d, angle), rows,
              description='Single-start screw with a continuous trapezoidal helix and flat tooth crests.',
              application='Pair with a matching travel nut in a compact linear stage, vise or carriage.',
              principle=geometry + ' Set Length to cover the travel plus the nut and end supports.',
              keywords=['power screw', 'threaded rod', 'trapezoidal screw', 'ходовий гвинт',
                        'трапецеїдальний гвинт', 'гвинтова передача', 'різьбовий стрижень'],
              seat={'Nominal root diameter': lambda d: mm(d['Major']-d['Pitch'])}, **shared)


def generate(slug):
    group = 'motion/linear-motion'
    if slug.startswith('acme-'):
        screw_set(slug, ACME, 29, 'Acme')
    elif slug.startswith('tr-'):
        screw_set(slug, TR, 30, 'Tr')
    elif slug == 'linear-shaft':
        rows = [dict(Diameter=d, Length=l, PilotDiameter=hole, PilotDepth=depth)
                for d, hole, depth in [(10, 4.2, 10), (6, 2.5, 7), (8, 3.3, 8), (12, 5, 12),
                                       (16, 6.8, 16), (20, 8.5, 20)]
                for l in (100, 200)]
        build(group, slug, 'End-drilled linear shaft', linear_shaft, rows,
              description='Round steel guide with chamfered ends and a blind axial pilot at each end.',
              application='Mount between support plates for a linear bushing or a sliding bearing block.',
              principle='Both pilot diameters and depths change together. Keep twice the pilot depth below '
                        'Length. The pilot holes are plain so a thread can be added after sizing.',
              keywords=['linear shaft', 'guide rod', 'linear rail', 'лінійний вал', 'напрямний вал',
                        'вал з отворами', 'напрямна', 'направляюча'],
              options={'Diameter': 'Diameter', 'Length': 'Length'}, specs={'Material': 'Steel'},
              seat={'End pilot': 'PilotDiameter', 'Pilot depth': 'PilotDepth'})
    elif slug == 'linear-bearing-block':
        rows = [dict(Bore=b, Length=l, Width=w, Height=h, SleeveDiameter=s, MountHole=hole)
                for b, l, w, h, s, hole in [(10, 36, 40, 24, 16, 4.5), (6, 24, 26, 16, 10, 3.4),
                                            (8, 30, 32, 20, 13, 3.4), (12, 40, 46, 27, 18, 5.5),
                                            (16, 48, 56, 34, 24, 6.6), (20, 52, 60, 40, 30, 6.6)]]
        build(group, slug, 'Linear bearing block', bearing_block, rows, bodies=2,
              description='Aluminum carriage with a replaceable bronze sleeve and four mounting holes.',
              application='Fit the block on a round guide shaft. Use a second parallel rail to resist rotation.',
              principle='Set Bore for the shaft and SleeveDiameter for the outer bearing seat. The fixing '
                        'pattern follows the block length and width. The bevel leaves a flat seat around '
                        'each mounting hole. Add running clearance for the actual fit.',
              keywords=['linear bushing', 'linear bearing', 'guide block', 'carriage', 'plain slide',
                        'лінійний підшипник', 'лінійна втулка', 'каретка', 'підшипник ковзання'],
              options={'Bore': 'Bore', 'Length': 'Length'}, specs={'Width': 'Width', 'Height': 'Height'},
              seat={'Sleeve diameter': 'SleeveDiameter', 'Hole diameter': 'MountHole',
                    'Across shaft': lambda d: mm(d['Width']*.74), 'Along shaft': lambda d: mm(d['Length']*.7)})
    elif slug == 'linear-actuator':
        rows = [dict(Stroke=s, BarrelDiameter=b, RodDiameter=r, PinBore=h, Extension=s/2)
                for s, b, r, h in [(50, 24, 10, 8), (20, 16, 6, 5), (30, 20, 8, 6),
                                   (75, 28, 12, 10), (100, 32, 14, 12)]]
        build(group, slug, 'Pin-mounted linear actuator', actuator, rows, bodies=2,
              description='Telescoping actuator with parallel pin eyes on the fixed barrel and sliding rod.',
              application='Check pin spacing and available travel in a linkage, hatch or adjustable support.',
              principle='Set Stroke before Extension. The rod stops at zero and full stroke. PinSpacing tracks '
                        'the current eye centers. The model represents the outside envelope and sliding fit.',
              keywords=['linear actuator', 'piston', 'cylinder', 'push rod', 'лінійний актуатор',
                        'лінійний привід', 'шток', 'циліндр', 'електроактуатор'],
              options={'Stroke': 'Stroke', 'Barrel diameter': 'BarrelDiameter'},
              specs={'Rod diameter': 'RodDiameter', 'Extension': 'Extension'},
              seat={'Pin bore': 'PinBore', 'Eye width': lambda d: mm(1.15*d['RodDiameter']),
                    'Retracted centers': lambda d: mm(d['Stroke'] + 2*d['BarrelDiameter'] + 3*d['PinBore']),
                    'Extended centers': lambda d: mm(2*d['Stroke'] + 2*d['BarrelDiameter'] + 3*d['PinBore'])},
              notes={'Extension': 'Distance moved from the fully retracted position. Use 0 to Stroke.'})
    elif slug == 'shock-absorber':
        rows = [dict(Stroke=s, Diameter=d, Length=l, RodDiameter=r, Flange=f, Hole=h, Compression=0)
                for s, d, l, r, f, h in [(12, 20, 50, 8, 38, 4.5), (5, 12, 28, 5, 24, 3.4),
                                         (8, 16, 40, 6, 30, 3.4), (18, 25, 65, 10, 46, 5.5),
                                         (25, 32, 80, 14, 58, 6.6)]]
        build(group, slug, 'Flanged shock absorber', absorber, rows, bodies=3,
              description='Compact end stop with a sliding steel plunger, elastic bumper and mounting flange.',
              application='Check mounting clearance at the end of a linear slide or conveyor stop.',
              principle='Compression moves the bumper toward the housing up to Stroke. Keep Length greater '
                        'than Stroke plus Diameter. The model shows travel without calculating energy absorption.',
              keywords=['shock absorber', 'damper', 'linear buffer', 'end stop', 'амортизатор',
                        'демпфер', 'буфер', 'обмежувач ходу'],
              options={'Stroke': 'Stroke', 'Body diameter': 'Diameter'},
              specs={'Case length': 'Length', 'Rod diameter': 'RodDiameter', 'Compression': 'Compression'},
              seat={'Flange diameter': 'Flange', 'Mounting hole': 'Hole',
                    'Bolt circle': lambda d: mm((d['Flange']+d['Diameter'])/2)},
              notes={'Compression': 'Bumper travel from the free position. Use 0 to Stroke.'})
    elif slug == 'rod-end':
        rows = [dict(Bore=b, EyeDiameter=od, BallWidth=w, Reach=l, Pilot=hole)
                for b, od, w, l, hole in [(8, 24, 11, 38, 6.8), (5, 16, 7, 27, 4.2), (6, 19, 8, 31, 5),
                                          (10, 29, 14, 46, 8.5), (12, 34, 16, 54, 10.2)]]
        build(group, slug, 'Spherical rod end', rod_end, rows, bodies=2,
              description='Through-bored ball in a steel eye with a plain axial pilot for the link.',
              application='Place the pin center on a linkage pivot to check rod alignment and joint clearance.',
              principle='Reach runs from the socket end to the ball center. Match Bore to the pin and Pilot to '
                        'the link. The spherical seat includes a small modeling gap. Add threads as needed.',
              keywords=['rod end', 'heim joint', 'ball joint', 'spherical bearing', 'шарнірний наконечник',
                        'сферичний шарнір', 'шарнірна головка', 'наконечник тяги'],
              options={'Bore': 'Bore', 'Reach': 'Reach'}, specs={'Eye diameter': 'EyeDiameter'},
              seat={'Ball width': 'BallWidth', 'Link pilot': 'Pilot',
                    'Pilot depth': lambda d: mm(d['Reach']-.6*d['EyeDiameter'])})
    elif slug == 'track-roller':
        rows = [dict(Bore=b, Outside=od, Width=w) for b, od, w in [
            (8, 30, 12), (5, 20, 8), (6, 24, 10), (10, 40, 16), (12, 48, 20)]]
        build('motion/rollers', slug, 'V-groove track roller', track_roller, rows, bodies=2,
              description='Steel guide roller with a 90° V track and projecting inner sleeve.',
              application='Lay out a V rail carriage, edge guide or sliding door track.',
              principle='Width measures the inner sleeve. The groove depth follows one quarter of Width. '
                        'The roller shows the running envelope with a small gap around the sleeve.',
              keywords=['track roller', 'guide wheel', 'v wheel', 'roller bearing', 'guide roller',
                        'напрямний ролик', 'опорний ролик', 'колесо з канавкою', 'ролик напрямної'],
              options={'Bore': 'Bore', 'Outside diameter': 'Outside', 'Width': 'Width'},
              specs={'Groove angle': '90°', 'Material': 'Steel'},
              seat={'Groove depth': lambda d: mm(d['Width']/4), 'Axle diameter': 'Bore'})
    elif slug == 'drive-roller':
        rows = [dict(Bore=b, Outside=od, Width=w, Tread=t, KeyWidth=k, KeyDepth=h)
                for b, od, w, t, k, h in [(10, 40, 35, 5, 3, 1.4), (6, 24, 18, 3, 2, 1),
                                          (8, 32, 25, 4, 2, 1), (12, 50, 50, 6, 4, 1.8), (16, 60, 75, 8, 5, 2.3)]]
        build('motion/rollers', slug, 'Rubber drive roller', drive_roller, rows, bodies=2,
              description='Rubber tire on an aluminum hub with a straight internal keyway.',
              application='Use as a feed wheel, conveyor drive roller or friction drive in a compact assembly.',
              principle='Outside includes the rubber on both sides. Set Tread for radial thickness. Leave '
                        'enough hub wall beyond KeyDepth when increasing the bore.',
              keywords=['drive roller', 'feed roller', 'rubber wheel', 'friction roller', 'pinch roller',
                        'привідний ролик', 'приводний ролик', 'гумовий ролик', 'ролик подачі'],
              options={'Bore': 'Bore', 'Outside diameter': 'Outside', 'Width': 'Width'},
              specs={'Tread thickness': 'Tread', 'Hub diameter': lambda d: mm(d['Outside']-2*d['Tread'])},
              seat={'Keyseat width': 'KeyWidth', 'Keyseat depth': 'KeyDepth'})
    else:
        raise ValueError(slug)


if __name__ == '__main__':
    for item in sys.argv[1:] or [
            'linear-shaft', 'linear-bearing-block', 'linear-actuator', 'shock-absorber', 'rod-end',
            'track-roller', 'drive-roller', 'acme-lead-screw', 'acme-flange-nut', 'tr-lead-screw', 'tr-flange-nut']:
        generate(item)

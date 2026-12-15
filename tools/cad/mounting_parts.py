"""Editable clips, matching grooved pins, shims, anchors and loop fittings.

Run python3 tools/cad/mounting_parts.py [item-name ...] from the checkout.
"""
import sys

from component import build
from hardware import mm, profile
from motion import Part, ROOT, STEEL, run


def eye(d):
    p = Part(**d, EyeRadius='(Opening + WireDiameter)/2',
             EyeHeight='ShoulderHeight + EyeRadius + WireDiameter*0.30')
    p.add('solid.torus', name='Closed loop', body_name='Eye bolt', major='EyeRadius',
          minor='WireDiameter/2', center=[0, 'EyeHeight', 0])
    p.add('solid.cylinder', name='Shoulder', diameter='ShoulderDiameter', axis='Y',
          height='ShoulderHeight', operation='join')
    p.add('solid.cylinder', name='Shank', diameter='Nominal', height='Length',
          base=[0, '-Length', 0], axis='Y', operation='join')
    p.add('solid.thread', name='Metric thread', face=[d['Nominal']/2, -d['Length']*.8, 0],
          modeled=True, tip='start', ease_out='short', length='min(Length, ThreadLength)')
    p.finish('Eye bolt', STEEL)
    return p


def u_bolt(d):
    p = Part(**d, Spacing='Opening + Nominal', Run='Length - Opening/2')
    p.add('solid.torus', name='Bend', body_name='U-bolt', major='Spacing/2', minor='Nominal/2')
    p.add('solid.box', name='Half turn', operation='cut', corner=['-Spacing', '-Spacing', '-Nominal'],
          length='Spacing*2', width='Spacing', height='Nominal*2')
    for side, sign in [('Left', '-'), ('Right', '')]:
        p.add('solid.cylinder', name=side + ' leg', diameter='Nominal', height='Run',
              base=[sign+'Spacing/2', '-Run', 0], axis='Y', operation='join')
    for side, sign in [('Left', -1), ('Right', 1)]:
        x = sign*(d['Opening']+d['Nominal'])/2
        p.add('solid.thread', name=side + ' thread', face=[x, -(d['Length']-d['Opening']/2)*.8, d['Nominal']/2],
              modeled=True, tip='start', ease_out='short', length='min(Run, ThreadLength)')
    p.finish('U-bolt', STEEL)
    return p


def rivet_nut(d):
    p = Part(**d, Clearance='(BodyDiameter + Nominal)/2')
    p.cylinder('Sleeve', 'BodyDiameter', 'Length', body_name='Rivet nut')
    p.cylinder('Flange', 'FlangeDiameter', 'FlangeHeight', 'Length', 'join')
    p.bore('Length + FlangeHeight', 'Nominal')
    p.cylinder('Crimp cavity', 'Clearance', 'Length + FlangeHeight - ThreadLength + 1 mm',
               'ThreadLength', 'cut')
    p.add('solid.thread', name='Internal thread', face=[d['Nominal']/2, 0, d['ThreadLength']/5],
          modeled=True, tip='both')
    p.finish('Rivet nut', STEEL)
    return p


def cup(d):
    p = Part(**d, Floor='Height - (SeatDiameter - Bore)/2')
    # Equal axial and radial runs give a 90 degree included angle.
    p.steps.extend(profile('Countersunk section', [
        ['Bore/2', 0], ['Outer/2', 0], ['Outer/2', '-Height * 0.72'],
        ['Outer/2 - Height * 0.28', '-Height'], ['SeatDiameter/2', '-Height'],
        ['Bore/2', '-Floor']]))
    p.add('solid.revolve', name='90 degree cup', axis='Z', body_name='Cup washer')
    p.finish('Cup washer', '#bdc4ce', material='Stainless Steel')
    return p


def ring_shim(d):
    p = Part(**d)
    p.cylinder('Shim stock', 'Outside', 'Thickness', body_name='Ring shim')
    p.bore('Thickness')
    p.finish('Ring shim', STEEL, material='Stainless Steel')
    return p


def slotted_shim(d):
    p = Part(**d)
    p.add('solid.box', name='Shim stock', body_name='Slotted shim',
          corner=['-Width/2', '-Length/2', 0], width='Length', length='Width', height='Thickness')
    p.bore('Thickness', 'SlotWidth')
    p.add('solid.box', name='Slide-in slot', operation='cut', length='SlotWidth',
          width='Length/2 + 1 mm', height='Thickness + 2 mm',
          corner=['-SlotWidth/2', '-Length/2 - 1 mm', -1])
    p.finish('Slotted shim', STEEL, material='Stainless Steel')
    return p


def pin(d):
    p = Part(**d, Lead='Diameter * 0.08')
    end = 'Diameter/2 - Lead'
    p.steps.extend(profile('Pin with two clip seats', [
        [0, 0], [end, 0], ['Diameter/2', '-Lead'],
        ['Diameter/2', '-EndLand'], ['GrooveDiameter/2', '-EndLand'],
        ['GrooveDiameter/2', '-EndLand - GrooveWidth'], ['Diameter/2', '-EndLand - GrooveWidth'],
        ['Diameter/2', 'EndLand + GrooveWidth - Length'], ['GrooveDiameter/2', 'EndLand + GrooveWidth - Length'],
        ['GrooveDiameter/2', 'EndLand - Length'], ['Diameter/2', 'EndLand - Length'],
        ['Diameter/2', 'Lead - Length'], [end, '-Length'], [0, '-Length']]))
    p.add('solid.revolve', name='Turn journal and grooves', axis='Z', body_name='Grooved pin')
    p.finish('Grooved pin', STEEL)
    return p


def crescent(d):
    # Offset the outside circle away from the entry for a tapered band.
    p = Part(**d, Eccentricity='(Outside - GrooveDiameter)*0.22',
             EndClearance='GrooveWidth - Thickness', GrooveDepth='(ShaftDiameter - GrooveDiameter)/2')
    p.add('solid.cylinder', name='Outer curve', body_name='Crescent clip',
          base=[0, '-Eccentricity', 0], diameter='Outside', height='Thickness')
    p.bore('Thickness', 'GrooveDiameter')
    p.add('solid.box', name='Radial opening', operation='cut', length='Opening',
          width='Outside', height='Thickness + 2 mm', corner=['-Opening/2', 0, -1])
    p.add('material.create', name='Spring steel', density_g_cm3=7.85, color='#657180')
    p.finish('Crescent clip', '#657180', material='Spring steel')
    return p


# Both mating parts use the same groove dimensions. These are configurable
# design examples, independent of the DIN and JIS retaining ring series.
# Shaft, groove diameter, groove width, clip thickness, OD, opening, pin length.
CLIPS = [
    (8, 7.2, .85, .8, 12, 5.8, 32), (3, 2.6, .45, .4, 5, 2.1, 12),
    (4, 3.5, .55, .5, 6.5, 2.8, 16), (5, 4.4, .65, .6, 8, 3.5, 20),
    (6, 5.4, .75, .7, 9, 4.3, 24), (10, 9, 1.1, 1, 15, 7.2, 40),
]


def thread(d):
    return f"M{d['Nominal']:g}"


def verify_threads(folder, make, rows):
    # Let SolidCraft pick the pitch from the cylindrical face each time the
    # selected row changes. Check the resulting features, including both legs.
    model = folder / 'model.sc'
    p = Part()
    p.add('config.table')
    table, = run(p.steps, '--in', model)
    p = Part()
    for row in table['rows']:
        p.add('config.activate', row=row['name'], refuse_failures=True)
        p.add('model.threads')
    result = run(p.steps, '--in', model)
    for d, report in zip(rows, result[1::2], strict=True):
        threads = report['threads']
        assert len(threads) == (2 if make == u_bolt else 1)
        for t in threads:
            assert t['designation'] == thread(d) and t['internal'] == (make == rivet_nut)
            assert abs(t['end'] - t['start'] - d['ThreadLength']) < .001
        if make == u_bolt:
            pitch = abs(threads[0]['axis_point'][0] - threads[1]['axis_point'][0])
            assert abs(pitch - d['Opening'] - d['Nominal']) < .001


def generate(slugs):
    def add(group, slug, name, make, rows, **fields):
        if slugs and slug not in slugs:
            return
        build('fastening/' + group, slug, name, make, rows, **fields)
        if make in (eye, u_bolt, rivet_nut):
            verify_threads(ROOT.parent / 'fastening' / group / slug, make, rows)

    add('eye-bolts', 'closed-eye-bolt', 'Closed eye bolt', eye, [
        dict(Nominal=n, Length=l, ThreadLength=t, Opening=o, WireDiameter=n,
             ShoulderDiameter=sd, ShoulderHeight=h)
        for n, l, t, o, sd, h in [(6, 18, 12, 16, 14, 4), (4, 12, 8, 10, 9, 3),
                                   (5, 16, 10, 12, 11, 3.5), (8, 24, 16, 20, 18, 5)]
    ], family='loop-bolt', standard='Closed eye',
          options={'Thread': thread, 'Length': 'Length', 'Eye opening': 'Opening'},
          specs={'Material': 'Steel', 'Wire diameter': 'WireDiameter', 'Thread length': 'ThreadLength',
                 'Outside diameter': lambda d: mm(d['Opening']+2*d['WireDiameter'])},
          seat={'Shoulder diameter': 'ShoulderDiameter', 'Shoulder height': 'ShoulderHeight'},
          notes={'Length': 'Distance from the shoulder to the free tip.',
                 'ThreadLength': 'Threaded length from the free tip, limited to the shank length.',
                 'Opening': 'Clear diameter through the eye.'},
          description='Closed round eye with a flat shoulder and an adjustable threaded shank.',
          application='Locate a return spring or a cable guide on a bracket. This layout model has no lifting rating.',
          principle='The shoulder seats against the bracket. The eye stays centered on the shank as the opening changes.',
          keywords=['eyebolt', 'loop bolt', 'spring anchor', 'рим-болт', 'римболт', 'болт з кільцем', 'вушко'])

    add('eye-bolts', 'round-u-bolt', 'Round U-bolt', u_bolt, [
        dict(Nominal=n, Length=l, ThreadLength=t, Opening=o)
        for n, l, t, o in [(6, 42, 14, 22), (4, 26, 9.1, 12), (5, 34, 12, 16), (8, 48, 16, 26)]
    ], family='loop-bolt', standard='Round U',
          options={'Thread': thread, 'Inside width': 'Opening', 'Length': 'Length'},
          specs={'Material': 'Steel', 'Thread length per leg': 'ThreadLength',
                 'Overall length': lambda d: mm(d['Length']+d['Nominal'])},
          seat={'Hole spacing': lambda d: mm(d['Opening']+d['Nominal']),
                'Straight leg': lambda d: mm(d['Length']-d['Opening']/2)},
          notes={'Length': 'Distance from the tips to the inside of the bend.',
                 'Opening': 'Clear width between the two straight legs.',
                 'ThreadLength': 'Threaded length from both tips, limited to each straight leg.'},
          description='Round bend with parallel legs and two matching threaded ends.',
          application='Secure a round guide tube to a plate. Allow clearance around the tube and space for two nuts.',
          principle='Opening sets the inside width. Add one thread diameter to obtain the pitch of the two mounting holes.',
          keywords=['U bolt', 'U-bolts', 'ubolt', 'pipe hanger', 'tube clamp', 'скоба', 'хомут', 'U-болт', 'П-подібний болт'])

    add('anchors', 'blind-rivet-nut', 'Blind rivet nut', rivet_nut, [
        dict(Nominal=n, Length=l, ThreadLength=t, BodyDiameter=b, FlangeHeight=h, FlangeDiameter=f)
        for n, l, t, b, h, f in [(6, 15, 7, 9, 1.5, 13), (3, 9, 4, 5, .8, 7),
                                  (4, 11, 5, 6, 1, 9), (5, 13, 6, 7, 1, 10), (8, 18, 9, 11, 1.5, 16)]
    ], family='anchor', options={'Thread': thread, 'Body diameter': 'BodyDiameter', 'Length': 'Length'},
          specs={'Material': 'Steel', 'Thread length': 'ThreadLength', 'Flange height': 'FlangeHeight'},
          seat={'Flange diameter': 'FlangeDiameter', 'Unformed body length': 'Length',
                'Collapsible section': lambda d: mm(d['Length']-d['ThreadLength'])},
          notes={'Length': 'Unformed sleeve length under the flange.',
                 'ThreadLength': 'Length of the tapped lower sleeve. Leave a section for crimping.'},
          description='An open-ended, flanged insert for sheet panels, shown before crimping.',
          application='Add a removable screw connection to a thin enclosure wall with access from one side.',
          principle='The threaded end draws up to form a bulge behind the sheet. Check the panel grip and mounting hole against the actual insert.',
          keywords=['rivnut', 'nutsert', 'threaded insert', 'sheet metal anchor', 'гайка-заклепка', 'різьбова заклепка', 'заклепкова гайка'])

    add('washers', 'cup-washer', 'Countersunk cup washer', cup, [
        dict(Bore=b, Outer=o, Height=h, SeatDiameter=s)
        for b, o, h, s in [(6.6, 18, 4.5, 13), (3.4, 9, 2.5, 6.8), (4.5, 12, 3, 9),
                           (5.5, 15, 4, 11), (8.5, 23, 6, 17.5)]
    ], family='washer', standard='90° cup',
          options={'Screw size': lambda d: f"M{int(d['Bore'])}", 'Bore': 'Bore'},
          specs={'Material': 'Stainless steel', 'Outside diameter': 'Outer', 'Height': 'Height'},
          seat={'Seat diameter': 'SeatDiameter', 'Seat angle': '90°',
                'Seat depth': lambda d: mm((d['SeatDiameter']-d['Bore'])/2)},
          notes={'SeatDiameter': 'Mouth of the countersink. Keep the seat depth smaller than Height.'},
          description='Flanged finishing washer with a 90° seat for a countersunk screw.',
          application='Fit a tapered screw head to a flat panel without cutting a recess into its surface.',
          principle='The cone supports the screw head and the flat underside spreads contact over a wider area.',
          keywords=['cup washer', 'finish washer', 'countersink', 'потайна шайба', 'шайба під потайну головку'])

    add('shims', 'ring-shim', 'Ring shim', ring_shim, [
        dict(Bore=b, Outside=o, Thickness=t)
        for b, o in [(8.1, 14), (5.1, 10), (12.1, 18)] for t in (.2, .1)
    ], family='shim', standard='Ring',
          options={'Bore': 'Bore', 'Thickness': 'Thickness'},
          specs={'Material': 'Stainless steel', 'Outside diameter': 'Outside'},
          seat={'Radial contact width': lambda d: mm((d['Outside']-d['Bore'])/2)},
          description='Thin annular shim for setting axial clearance on a shaft.',
          application='Adjust the spacing behind a bearing, gear or pulley without changing the main spacer.',
          principle='Choose a bore that clears the shaft and an outside diameter that bears on the intended face.',
          keywords=['round shim', 'shim ring', 'spacer washer', 'shaft shim', 'регулювальна шайба', 'проставна шайба'])

    add('shims', 'slotted-shim', 'Slotted shim', slotted_shim, [
        dict(SlotWidth=s, Width=w, Length=l, Thickness=t)
        for s, w, l in [(7, 25, 30), (5, 20, 25), (11, 40, 50)] for t in (.25, .5)
    ], family='shim', standard='Slotted',
          options={'Slot width': 'SlotWidth', 'Thickness': 'Thickness'},
          specs={'Material': 'Stainless steel', 'Width': 'Width', 'Length': 'Length'},
          seat={'Slot center from edge': lambda d: mm(d['Length']/2)},
          description='Rectangular alignment shim with a round-ended opening from the short edge.',
          application='Adjust the height of a motor foot or bearing block around an existing mounting screw.',
          principle='The open slot slides around the screw shank. Set Thickness to the required change in height.',
          keywords=['U shim', 'motor foot', 'alignment shim', 'прокладка регулювальна', 'П-подібна шайба', 'прорізна прокладка'])

    add('pins', 'grooved-pin', 'Double-groove pivot pin', pin, [
        dict(Diameter=d, Length=l, GrooveDiameter=g, GrooveWidth=w, EndLand=d/4)
        for d, g, w, _, _, _, l in CLIPS
    ], family='pin', standard='Double groove',
          options={'Diameter': 'Diameter', 'Length': 'Length'},
          specs={'Material': 'Steel', 'End land': 'EndLand'},
          seat={'Groove diameter': 'GrooveDiameter', 'Groove width': 'GrooveWidth',
                'Between grooves': lambda d: mm(d['Length']-2*(d['EndLand']+d['GrooveWidth']))},
          notes={'EndLand': 'Distance from either end face to the first groove edge.'},
          description='Headless pivot pin with two matching circumferential grooves and chamfered tips.',
          application='Pin a linkage or free-running roller between two crescent clips of the same nominal shaft size.',
          principle='The length between the inner edges of the grooves sets the available width for the joint and any shims.',
          keywords=['grooved pin', 'hinge pin', 'pivot axle', 'палець з канавками', 'вісь', 'палець шарніра'])

    add('retaining-rings', 'crescent-ring', 'Crescent retaining ring', crescent, [
        dict(ShaftDiameter=d, GrooveDiameter=g, GrooveWidth=w, Thickness=t, Outside=o, Opening=a)
        for d, g, w, t, o, a, _ in CLIPS
    ], family='retaining-ring', standard='Crescent',
          options={'Shaft diameter': 'ShaftDiameter'},
          specs={'Material': 'Spring steel', 'Thickness': 'Thickness', 'Opening': 'Opening',
                 'Outside diameter': 'Outside'},
          seat={'Groove diameter': 'GrooveDiameter', 'Groove width': 'GrooveWidth',
                'Axial clearance': lambda d: mm(d['GrooveWidth']-d['Thickness'])},
          notes={'ShaftDiameter': 'Diameter outside the groove on the matching pin.',
                 'GrooveWidth': 'Pin groove width. Allow axial clearance for the clip.',
                 'GrooveDiameter': 'Inside diameter of the ring seated in the pin groove.',
                 'Opening': 'Gap across the tips. Keep it narrower than the groove diameter.'},
          description='Radial clip with a tapered band and a plain opening, shown seated in the shaft groove.',
          application='Locate a linkage on the matching double-groove pivot pin where axial access is limited.',
          principle='An offset outer curve leaves a broad back and two narrow tips. The opening is smaller than the groove diameter.',
          keywords=['C-clip', 'crescent clip', 'radial ring', 'retaining clip', 'серпоподібне кільце', 'стопорна скоба'])


if __name__ == '__main__':
    generate(sys.argv[1:])

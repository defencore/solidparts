"""Generate ISO 7045, 7046-1 and 7047 screw sets with type H cross recesses."""
import iso_screws as iso
from iso_screws import LENGTHS, SIZES
from screws import CUTTER, THREADS, Script, mm

PAN, FLAT, RAISED = 'cross-pan-head', 'cross-countersunk', 'cross-raised-countersunk'
LABELS = {
    PAN: ('ISO 7045', 'Cross recessed pan head screw', 'PH pan'),
    FLAT: ('ISO 7046-1', 'Cross recessed countersunk screw', 'PH flat'),
    RAISED: ('ISO 7047', 'Cross recessed raised countersunk screw', 'PH oval'),
}
# Actual head diameter, height k, cross span m and representative penetration in mm.
# The raised crown is additional to both k and the nominal screw length.
HEADS = {
    PAN: {3: (5.6, 2.4, 3, 1.6), 4: (8, 3.1, 4.4, 2.15),
          5: (9.5, 3.7, 4.9, 2.65), 6: (12, 4.6, 6.9, 3.35)},
    FLAT: {3: (5.5, 1.65, 3.2, 1.9), 4: (8.4, 2.7, 4.6, 2.35),
           5: (9.3, 2.7, 5.2, 2.95), 6: (11.3, 3.3, 6.8, 3.25)},
    RAISED: {3: (5.5, 1.65, 3.4, 2), 4: (8.4, 2.7, 5.2, 2.95),
             5: (9.3, 2.7, 5.4, 3.15), 6: (11.3, 3.3, 7.3, 3.75)},
}
PAN_RADIUS = {3: 5, 4: 6.5, 5: 8, 6: 10}
RISE = {3: .7, 4: 1, 5: 1.2, 6: 1.4}
DRIVES = {3: ('PH1', .97), 4: ('PH2', 1.47), 5: ('PH2', 1.47), 6: ('PH3', 2.41)}
DATUM = {
    PAN: 'Underside of head',
    FLAT: 'Top of head',
    RAISED: 'Rim plane below crown',
}
KEYWORDS = ['cross recess', 'phillips', 'PH', 'type H', 'хрестовий шліц', 'хрестоподібний', 'під хрест']
DESCRIPTIONS = {
    PAN: (
        'A steel machine screw with a shallow domed pan head, a flat bearing face and a type H cross recess.',
        'Use on covers, brackets and electronics housings with space above the surface for the head.',
        'The head rests on the panel. The seat tool creates a through clearance hole. Measure Length under the head.',
        KEYWORDS + ['pan head', 'напівкругла головка', 'з напівкруглою головкою']),
    FLAT: (
        'A steel screw with a flat top, a 90° countersunk bearing face and a deep type H cross recess.',
        'Use for a flush finish on panels and moving surfaces.',
        'Length includes the entire head. The seat tool extends the 90° cone to the top face.',
        KEYWORDS + ['flat head', 'flush', 'потайний гвинт', 'потайна головка', 'з потайною головкою']),
    RAISED: (
        'A steel screw with a rounded crown above a 90° countersink and a type H cross recess.',
        'Use for trim and cover plates where a small rounded projection is acceptable.',
        'Length runs from the tip to the plane of the head rim. The crown rises above that plane. '
        'Use CrownRise to adjust the projection without changing the seat.',
        KEYWORDS + ['oval head', 'raised head', 'напівпотайний гвинт', 'напівпотайна головка', 'овальна головка']),
}


def screw_values(style, d, length):
    diameter, height, span, depth = HEADS[style][d]
    values = dict(Nominal=mm(d), Length=mm(length), HeadDiameter=mm(diameter), HeadHeight=mm(height),
                  RecessSpan=mm(span), RecessDepth=mm(depth), WingWidth=mm(DRIVES[d][1]))
    if style == PAN:
        values.update(CrownRadius=mm(PAN_RADIUS[d]))
    elif style == RAISED:
        values.update(CrownRise=mm(RISE[d]))
    values['ThreadLength'] = 'Length - Nominal * 0.05' if style == PAN else 'Length - HeadHeight'
    return values


def seat_values(style, d):
    return iso.seat_values(iso.PAN if style == PAN else iso.FLAT, d)


def add_tool(script, style, kit, d=6, through=40):
    iso.add_tool(script, iso.PAN if style == PAN else iso.FLAT, kit, d, through, screw_body=LABELS[style][1])


def dimensions(style, d):
    diameter, height, span, depth = HEADS[style][d]
    tool = seat_values(style, d)
    specs = {'Pitch': mm(THREADS[d][0]), 'Head diameter': mm(diameter), 'Head height': mm(height),
             'Drive': DRIVES[d][0], 'Cross span': mm(span), 'Recess depth': mm(depth),
             'Length datum': DATUM[style], 'Material': 'Steel'}
    if style == RAISED:
        specs['Crown rise'] = mm(RISE[d])
        specs['Total head height'] = mm(height + RISE[d])
    seat = {'Clearance hole': tool['Clearance']}
    if style != PAN:
        seat.update({'Countersink diameter': tool['SinkDiameter'], 'Countersink angle': '90°'})
    return specs, seat


def cross_recess(script, style):
    """Loft a tapered four-wing recess, referenced at the nominal crown surface."""
    add, param = script.add, script.parameter
    top = {PAN: 'HeadHeight', FLAT: '0 mm', RAISED: 'CrownRise'}[style]
    # The loft starts slightly outside the head. Account for the crown sag so
    # that its four tips still reach the requested span at the actual surface.
    sag = '0 mm' if style == FLAT else 'CrownRadius - sqrt(CrownRadius^2 - (RecessSpan/2)^2)'
    param('Sag', sag, 'Drop from the theoretical center of the crown to the cross tips.')
    param('CrossArm', 'sqrt(RecessSpan^2 - WingWidth^2)/2', 'Arm length at the reference opening.')
    param('Mouth', 'CrossArm * (1 + 0.6 * (Sag + 0.1 mm) / (RecessDepth - Sag))',
          'Cutter reach above the opening.')
    # The root and interior corner reliefs approximate a driver for layout.
    sections = []
    for name, offset, arm, half in [
        ('Mouth sketch', f'{top} + 0.1 mm', 'Mouth', 'WingWidth / 2'),
        ('Root sketch', f'{top} - RecessDepth', 'CrossArm * 0.4', 'WingWidth * 0.375'),
    ]:
        shoulder = f'({half}) * 1.2'
        pts = [(arm, half), (shoulder, half), (half, shoulder), (half, arm)]
        points = [(x, y) for x, y in pts] + [(f'-({y})', x) for x, y in pts]
        points += [(f'-({x})', f'-({y})') for x, y in points]
        add('sketch.create', name=name, plane='XY', offset=offset)
        add('sketch.line', closed=True, points=points, infer=False)
        add('sketch.solve')
        add('sketch.finish')
        sections.append({'sketch': name})
    add('solid.loft', name='Type H cross recess', operation='cut', sections=sections)
    add('browser.visibility', items=[s['sketch'] for s in sections], visible=False)


def design(style, d=6, length=20):
    body = LABELS[style][1]
    script = Script()
    add, param = script.add, script.parameter
    comments = dict(Nominal='Change the diameter with Config Table to match the drive, head and seat.',
                    Length=f'{DATUM[style]} to the tip.',
                    HeadDiameter='Actual diameter at the head rim.',
                    HeadHeight='Height k from the shank to the rim.' if style != PAN else 'Pan head height.',
                    RecessSpan='Reference diameter across opposite wings of the type H recess.',
                    RecessDepth='Modeled recess depth from the theoretical crown center.',
                    WingWidth='Width across a wing of the cross recess.',
                    CrownRadius='Radius of the spherical pan head.',
                    CrownRise='Height above the seating plane. Excluded from Length.',
                    ThreadLength='Length of thread from the tip towards the head.')
    for key, value in screw_values(style, d, length).items():
        param(key, value, comments[key])
    if style == PAN:
        add('solid.cylinder', name='Pan blank', body_name=body, diameter='HeadDiameter', height='HeadHeight')
    else:
        param('Rim', 'HeadHeight - (HeadDiameter - Nominal) / 2', 'Straight wall above the 90 degree cone.')
        add('solid.cone', name='Countersunk head', body_name=body, diameter='Nominal',
            top_diameter='HeadDiameter', base=[0, 0, '-HeadHeight'], height='HeadHeight - Rim')
        add('solid.cylinder', name='Head rim', operation='join', diameter='HeadDiameter',
            base=[0, 0, '-Rim'], height='Rim' if style == FLAT else 'Rim + CrownRise')
    if style != FLAT:
        if style == RAISED:
            param('CrownRadius', 'CrownRise / 2 + HeadDiameter^2 / (8 * CrownRise)',
                  'Spherical radius through the rim, based on the selected rise.')
        top = 'HeadHeight' if style == PAN else 'CrownRise'
        add('solid.sphere', name='Spherical crown', operation='intersect',
            center=[0, 0, f'{top} - CrownRadius'], radius='CrownRadius')
    add('solid.cylinder', name='Shank', operation='join', diameter='Nominal', base=[0, 0, '-Length'],
        height='Length' if style == PAN else 'Length - HeadHeight')
    if style == PAN:
        add('solid.fillet', name='Neck radius', edges=[[d / 2, 0, 0]], radius='Nominal * 0.05')
    cross_recess(script, style)
    add('solid.thread', name='Metric coarse thread', face=[d / 2, 0, -length * .8],
        length='ThreadLength', modeled=True, tip='start', ease_out='short')
    add('material.assign', bodies=[body], material='Steel')
    return script


SERIES = iso.ScrewSeries(LABELS, DESCRIPTIONS, screw_values, seat_values, dimensions, design, add_tool)


def verify(report, style, d, length, mode='model', through=40):
    bodies = {body['name']: body for body in report['bodies']}
    assert len(bodies) == (2 if mode == 'kit' else 1)
    assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies.values())
    assert all(not step.get('error') and not step.get('warning') for step in report.get('timeline', []))
    assert all(not s['dof'] and s['status'] == 'solved' for s in report.get('sketches', []))
    if mode != 'seat':
        box = bodies[LABELS[style][1]]['bbox']
        diameter, height, _, _ = HEADS[style][d]
        radius = diameter / 2
        assert all(abs(a-b) < .01 for a, b in zip(box['min'] + box['max'][:2],
                   [-radius, -radius, -length, radius, radius])), box
        top = {PAN: height, FLAT: 0, RAISED: RISE[d]}[style]
        # Cutting the center of a spherical head removes the apex.
        assert -.01 <= top - box['max'][2] < (.01 if style == FLAT else .25), box
    if mode != 'model':
        tool = seat_values(style, d)
        r = float(tool.get('SinkDiameter', tool['Clearance']).split()[0]) / 2
        box = bodies[CUTTER]['bbox']
        expected = [-r, -r, -through if mode == 'seat' else -length, r, r, 0]
        assert all(abs(a-b) < .01 for a, b in zip(box['min'] + box['max'], expected)), box


if __name__ == '__main__':
    iso.main(SERIES, verify, __doc__)

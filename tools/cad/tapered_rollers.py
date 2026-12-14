"""Build editable 302 series tapered roller bearings with their cup seats."""
from bearing_series import build_series
from motion import CHROME, STEEL, Part


SLUG = 'tapered-roller-bearing'
# Series 302. Dimensions in millimeters: d, D, T, B (cone), C (cup).
SIZES = [
    ('30205', 25, 52, 16.25, 15, 13),
    ('30203', 17, 40, 13.25, 12, 11),
    ('30204', 20, 47, 15.25, 14, 12),
    ('30206', 30, 62, 17.25, 16, 14),
    ('30207', 35, 72, 18.25, 17, 15),
    ('30208', 40, 80, 19.75, 18, 16),
    ('30209', 45, 85, 20.75, 19, 16),
    ('30210', 50, 90, 21.75, 20, 17),
    ('30211', 55, 100, 22.75, 21, 18),
    ('30212', 60, 110, 23.75, 22, 19),
    ('30213', 65, 120, 24.75, 23, 20),
    ('30214', 70, 125, 26.25, 24, 21),
    ('30215', 75, 130, 27.25, 25, 22),
    ('30216', 80, 140, 28.25, 26, 22),
    ('30217', 85, 150, 30.5, 28, 24),
    ('30218', 90, 160, 32.5, 30, 26),
    ('30219', 95, 170, 34.5, 32, 27),
    ('30220', 100, 180, 37, 34, 29),
]
ROWS = [(code, d, od, t, dict(ConeWidth=b, CupWidth=c)) for code, d, od, t, b, c in SIZES]
COUNT = 14  # Representative internals, constant topology throughout the table.


def turn(p, name, section):
    p.add('sketch.create', plane='XZ', name=name + ' profile')
    p.add('sketch.line', closed=True, infer=False, points=[[r, f'-({z})'] for r, z in section])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name='Turn ' + name, axis='Z', operation='new', body_name=name)


def pitch(z):
    return f'(PitchRadius + (({z}) - Width/2)*tan(Tilt))'


def geometry(bore, od, width, ConeWidth, CupWidth):
    # Keep both sloping tracks tangent to the tilted roller's generators
    # (plus a small running gap). The two cone generators share an apex.
    p = Part(Bore=bore, OuterDiameter=od, Width=width, ConeWidth=ConeWidth, CupWidth=CupWidth,
             Tilt='11.5 deg', PitchRadius='(Bore + OuterDiameter)/4',
             RollerRadius='(OuterDiameter - Bore)*0.126', RunningGap='RollerRadius*0.023',
             EdgeBreak='Width*0.022',
             InnerTrack='(PitchRadius - RollerRadius*cos(Tilt))/(1 + RollerRadius/PitchRadius*tan(Tilt)*sin(Tilt))',
             OuterTrack='(PitchRadius + RollerRadius*cos(Tilt))/(1 - RollerRadius/PitchRadius*tan(Tilt)*sin(Tilt))')
    notes = {'ConeWidth': 'B, the inner ring width. Its large end stays at Width.',
             'CupWidth': 'C, the outer ring width from the housing datum. Match SeatDepth on the cutter.'}
    for step in p.steps:
        key = step['params']['name']
        if key in notes:
            step['params']['comment'] = notes[key]
    turn(p, 'Outer race', [
        ('OuterDiameter/2 - EdgeBreak', 0), ('OuterDiameter/2', 'EdgeBreak'),
        ('OuterDiameter/2', 'CupWidth - EdgeBreak'), ('OuterDiameter/2 - EdgeBreak', 'CupWidth'),
        (pitch('CupWidth') + '*OuterTrack/PitchRadius + RunningGap', 'CupWidth'),
        (pitch(0) + '*OuterTrack/PitchRadius + RunningGap', 0),
    ])
    turn(p, 'Inner race', [
        ('Bore/2 + EdgeBreak', 'Width - ConeWidth'), ('Bore/2', 'Width - ConeWidth + EdgeBreak'),
        ('Bore/2', 'Width - EdgeBreak'), ('Bore/2 + EdgeBreak', 'Width'),
        (pitch('Width') + ' - RollerRadius*0.44 - EdgeBreak', 'Width'),
        (pitch('Width') + ' - RollerRadius*0.44', 'Width - EdgeBreak'),
        (pitch('Width*0.8') + ' - RollerRadius*0.44', 'Width*0.8'),
        (pitch('Width*0.8') + '*InnerTrack/PitchRadius - RunningGap', 'Width*0.8'),
        (pitch('Width*0.16') + '*InnerTrack/PitchRadius - RunningGap', 'Width*0.16'),
        (pitch('Width*0.16') + ' - RollerRadius*0.55', 'Width*0.16'),
        (pitch('Width - ConeWidth') + ' - RollerRadius*0.55', 'Width - ConeWidth'),
    ])
    p.finish(['Outer race', 'Inner race'], STEEL)

    turn(p, 'Cage', [
        (pitch('Width*0.12') + ' - RollerRadius*0.11', 'Width*0.12'),
        (pitch('Width*0.12') + ' + RollerRadius*0.11', 'Width*0.12'),
        (pitch('Width*0.81') + ' + RollerRadius*0.11', 'Width*0.81'),
        (pitch('Width*0.81') + ' - RollerRadius*0.11', 'Width*0.81'),
    ])
    for pocket in (True, False):
        start, stop = ('Width*0.19', 'Width*0.73') if pocket else ('Width*0.21', 'Width*0.71')
        scale = '*RollerRadius/PitchRadius' + ('*1.04' if pocket else '')
        settings = (dict(operation='cut', targets=['Cage']) if pocket
                    else dict(operation='new', body_name='Roller 1'))
        p.add('solid.cone', name='Roller window' if pocket else 'Tapered roller',
              axis=['sin(Tilt)', 0, 'cos(Tilt)'], base=[pitch(start), 0, start],
              radius=pitch(start) + scale, top_radius=pitch(stop) + scale,
              height=f'({stop} - {start})/cos(Tilt)', **settings)
        if pocket:
            p.add('solid.pattern.circular', name='Cage windows', features=['Roller window'],
                  count=COUNT, axis='Z')
            p.finish('Cage', '#728298')
    p.add('solid.pattern.circular', name='Tapered rollers', bodies=['Roller 1'], axis='Z',
          count=COUNT, body_name_template='Roller {i}', body_name_start=2)
    p.finish([f'Roller {i}' for i in range(1, COUNT+1)], CHROME, .17)
    return p


if __name__ == '__main__':
    build_series(SLUG, ROWS, geometry, seat_depth='CupWidth')

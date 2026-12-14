"""Build parametric axial ball and needle bearings, including legacy sizes."""
import argparse

from bearing_series import build_series
from motion import BRONZE, CHROME, STEEL, Part

BALL, NEEDLE = 'thrust-ball-bearing', 'needle-thrust-bearing'

# Bearing designation, nominal bore, outer diameter and axial envelope in mm.
# Keep F8-16M and AXK1528 first for the existing default model URLs.
BALLS = [
    ('F8-16M', 8, 16, 5), ('F5-12M', 5, 12, 4), ('F6-14M', 6, 14, 5),
    ('F7-17M', 7, 17, 6), ('F9-20M', 9, 20, 7),
    ('51100', 10, 24, 9), ('51101', 12, 26, 9), ('51102', 15, 28, 9),
    ('51103', 17, 30, 9), ('51104', 20, 35, 10), ('51105', 25, 42, 11),
    ('51106', 30, 47, 11), ('51107', 35, 52, 12), ('51108', 40, 60, 13),
    ('51109', 45, 65, 14), ('51110', 50, 70, 14), ('51111', 55, 78, 16),
    ('51112', 60, 85, 17), ('51113', 65, 90, 18), ('51114', 70, 95, 18),
    ('51115', 75, 100, 19), ('51116', 80, 105, 19), ('51117', 85, 110, 19),
    ('51118', 90, 120, 22), ('51120', 100, 135, 25), ('51122', 110, 145, 25),
    ('51124', 120, 155, 25),
]

NEEDLES = [
    ('AXK1528', 15, 28, 2), ('AXK1024', 10, 24, 2), ('AXK1226', 12, 26, 2),
    ('AXK1730', 17, 30, 2), ('AXK2035', 20, 35, 2), ('AXK2542', 25, 42, 2),
    ('AXK3047', 30, 47, 2), ('AXK3552', 35, 52, 2), ('AXK4060', 40, 60, 3),
    ('AXK4565', 45, 65, 3), ('AXK5070', 50, 70, 3), ('AXK5578', 55, 78, 3),
    ('AXK6085', 60, 85, 3), ('AXK6590', 65, 90, 3), ('AXK7095', 70, 95, 4),
    ('AXK75100', 75, 100, 4), ('AXK80105', 80, 105, 4), ('AXK85110', 85, 110, 4),
    ('AXK90120', 90, 120, 4), ('AXK100135', 100, 135, 4), ('AXK110145', 110, 145, 4),
    ('AXK120155', 120, 155, 4),
]


def ring(p, name, bore, od, low, high, height, z=0, inner='Bore', outer='OuterDiameter'):
    p.cylinder(name + ' blank', outer, height, z, body_name=name)
    p.bore('Width', inner, targets=[name])
    p.chamfer(name + ' rim breaks', [(d, level) for d in (bore, od) for level in (low, high)])


def rolling_elements(p, name):
    # Apply the finish to the seed so the changing number of copies inherits it.
    p.finish(name + ' 1', CHROME, .17)
    p.add('solid.pattern.circular', name=name + ' array', bodies=[name + ' 1'], axis='Z',
          count='ElementCount', body_name_template=name + ' {i}', body_name_start=2)


def ball(bore, od, width):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, Pitch='(Bore + OuterDiameter) / 2',
             BallDia='(OuterDiameter - Bore) * 0.29', Race='(Width - BallDia * 0.8) / 2',
             CageWidth='BallDia * 0.40', EdgeBreak='BallDia * 0.055')
    p.add('parameters.add', name='ElementCount', expression='floor(pi * Pitch / (1.34 * BallDia))',
          unit='', comment='Illustrative ball count based on available pitch circumference.')
    diameter = (od-bore)*.29
    race = (width-diameter*.8)/2
    ring(p, 'Lower race', bore, od, 0, race, 'Race')
    ring(p, 'Upper race', bore, od, width-race, width, 'Race', 'Width - Race')
    p.add('solid.torus', name='Raceways', operation='cut', major='Pitch/2',
          minor='BallDia * 0.51', center=[0, 0, 'Width/2'])
    p.finish(['Lower race', 'Upper race'], STEEL)
    ring(p, 'Cage', bore+.5, od-.5, width/2-diameter*.2, width/2+diameter*.2,
         'CageWidth', '(Width - CageWidth)/2', 'Bore + 0.5 mm', 'OuterDiameter - 0.5 mm')
    center = ['Pitch/2', 0, 'Width/2']
    p.add('solid.sphere', name='Ball seat', operation='cut', center=center,
          diameter='BallDia * 1.035', targets=['Cage'])
    p.add('solid.pattern.circular', name='Seats', features=['Ball seat'], axis='Z', count='ElementCount')
    p.finish('Cage', BRONZE)
    p.add('solid.sphere', name='Rolling ball', operation='new', center=center,
          diameter='BallDia', body_name='Ball 1')
    rolling_elements(p, 'Ball')
    return p


def needle(bore, od, width):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, EdgeBreak='Width * 0.045',
             RollerStart='Bore/2 + Width * 0.55', RollerLength='(OuterDiameter - Bore)/2 - Width * 1.1',
             CageWidth='Width * 0.61', Clearance='Width * 0.035')
    p.add('parameters.add', name='ElementCount', unit='',
          expression='min(48, floor(2 * pi * RollerStart / (1.49 * Width)))',
          comment='Illustrative roller count limited by space at the inner edge of the slots.')
    ring(p, 'Cage', bore, od, width*.195, width*.805, 'CageWidth', '(Width - CageWidth)/2')
    p.add('solid.box', name='Roller window', operation='cut', length='RollerLength + 2 * Clearance',
          width='Width + 2 * Clearance', height='Width',
          corner=['RollerStart - Clearance', '-Width/2 - Clearance', 0])
    p.add('solid.pattern.circular', name='Windows', features=['Roller window'], axis='Z', count='ElementCount')
    p.finish('Cage', '#677384')
    p.add('solid.cylinder', name='Rolling needle', diameter='Width', axis='X', height='RollerLength',
          base=['RollerStart', 0, 'Width/2'], body_name='Roller 1')
    p.add('solid.chamfer', name='Roller end relief', distance='EdgeBreak',
          edges=[[x, width/2, width/2] for x in [bore/2+width*.55, od/2-width*.55]])
    rolling_elements(p, 'Roller')
    return p


def rebuild(slug):
    rows, shape = {BALL: (BALLS, ball), NEEDLE: (NEEDLES, needle)}[slug]
    ids = {code: f'd{d}' for code, d, _, _ in rows[:5]}
    specs = {'Cage': 'Bronze' if slug == BALL else 'Steel',
             'Thrust washers': 'Two included' if slug == BALL else 'Not included'}
    build_series(slug, rows, shape, seat_depth=None, ids=ids, extra_specs=specs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slugs', nargs='*')
    for slug in parser.parse_args().slugs or (BALL, NEEDLE):
        if slug not in (BALL, NEEDLE):
            parser.error(f'Unknown thrust bearing family {slug}')
        rebuild(slug)

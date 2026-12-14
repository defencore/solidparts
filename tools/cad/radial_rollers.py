"""Build the NU and HK layouts with editable dimensions and cage patterns."""
import sys

from hardware import profile
from motion import BRONZE, CHROME, STEEL, Part

NU = 'cylindrical-roller-bearing'
HK = 'drawn-cup-needle-bearing'

# Designation, shaft diameter (d or Fw), housing diameter D, axial width B or C.
NU_ROWS = [
    ('NU206', 30, 62, 16), ('NU202', 15, 35, 11), ('NU203', 17, 40, 12),
    ('NU204', 20, 47, 14), ('NU205', 25, 52, 15), ('NU207', 35, 72, 17),
    ('NU208', 40, 80, 18), ('NU209', 45, 85, 19), ('NU210', 50, 90, 20),
    ('NU212', 60, 110, 22), ('NU214', 70, 125, 24), ('NU216', 80, 140, 26),
    ('NU220', 100, 180, 34), ('NU224', 120, 215, 40), ('NU230', 150, 270, 45),
    ('NU240', 200, 360, 58),
]
HK_ROWS = [
    ('HK1212', 12, 18, 12), ('HK0306', 3, 6.5, 6), ('HK0408', 4, 8, 8),
    ('HK0509', 5, 9, 9), ('HK0608', 6, 10, 8), ('HK0808', 8, 12, 8),
    ('HK0810', 8, 12, 10), ('HK1010', 10, 14, 10), ('HK1012', 10, 14, 12),
    ('HK1412', 14, 20, 12), ('HK1512', 15, 21, 12), ('HK1616', 16, 22, 16),
    ('HK2016', 20, 26, 16), ('HK2520', 25, 32, 20), ('HK3020', 30, 37, 20),
    ('HK4020', 40, 47, 20), ('HK5020', 50, 58, 20), ('HK6020', 60, 68, 20),
]


def turn(p, body, section):
    # Axial station z is measured up from the lower face of the outer ring.
    p.steps.extend(profile(body + ' section', [[r, f'-({z})'] for r, z in section]))
    p.add('solid.revolve', name=body + ' revolution', axis='Z', body_name=body)
    p.finish(body, STEEL)


def outer_ring(p, body):
    turn(p, body, [
        ('LipRadius', '0'), ('OuterDiameter/2 - EdgeBreak', '0'),
        ('OuterDiameter/2', 'EdgeBreak'), ('OuterDiameter/2', 'Width - EdgeBreak'),
        ('OuterDiameter/2 - EdgeBreak', 'Width'), ('LipRadius', 'Width'),
        ('LipRadius', 'Width - LipWidth'), ('TrackRadius', 'Width - LipWidth'),
        ('TrackRadius', 'LipWidth'), ('LipRadius', 'LipWidth'),
    ])


def cage_and_rollers(p, roller, color, center, radius, axial):
    # Diameter-dependent counts keep web clearance between adjacent cage pockets.
    p.add('parameters.add', name='RollerCount', unit='',
          expression='min(32, floor(0.76 * pi * Pitch / RollerDiameter))')
    p.cylinder('Retainer blank', 'Pitch + RollerDiameter * 0.36', 'Width * 0.87',
               'Width * 0.065', body_name='Cage')
    p.bore('Width', 'Pitch - RollerDiameter * 0.36', targets=['Cage'])
    p.add('solid.cylinder', name='Roller window', operation='cut', targets=['Cage'],
          base=['Pitch/2', 0, 'EndGap - WindowPlay'], diameter='RollerDiameter * 1.05',
          height='Width - 2 * (EndGap - WindowPlay)')
    p.add('solid.pattern.circular', name='Cage windows', features=['Roller window'],
          axis='Z', count='RollerCount')
    p.finish('Cage', color)
    first = roller + ' 1'
    p.add('solid.cylinder', name=roller + ' blank', diameter='RollerDiameter',
          height='Width - 2 * EndGap', base=['Pitch/2', 0, 'EndGap'], body_name=first)
    p.add('solid.chamfer', name=roller + ' end breaks', distance='RollerDiameter * 0.045',
          edges=[[center, radius, z] for z in axial])
    p.finish(first, CHROME, .17)
    p.add('solid.pattern.circular', name=roller + ' array', bodies=[first], axis='Z',
          count='RollerCount', body_name_template=roller + ' {i}', body_name_start=2)


def cylindrical(bore, od, width):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, Pitch='(OuterDiameter + Bore) / 2',
             RollerDiameter='(OuterDiameter - Bore) * 0.255',
             TrackRadius='Pitch/2 + RollerDiameter * 0.512',
             InnerTrack='Pitch/2 - RollerDiameter * 0.512',
             LipRadius='Pitch/2 + RollerDiameter * 0.28', LipWidth='Width * 0.10',
             EndGap='Width * 0.125', WindowPlay='Width * 0.014', EdgeBreak='Width * 0.045')
    turn(p, 'Inner race', [
        ('Bore/2 + EdgeBreak', '0'), ('InnerTrack - EdgeBreak', '0'),
        ('InnerTrack', 'EdgeBreak'), ('InnerTrack', 'Width - EdgeBreak'),
        ('InnerTrack - EdgeBreak', 'Width'), ('Bore/2 + EdgeBreak', 'Width'),
        ('Bore/2', 'Width - EdgeBreak'), ('Bore/2', 'EdgeBreak'),
    ])
    outer_ring(p, 'Outer race')
    cage_and_rollers(p, 'Roller', BRONZE, (bore+od)/4, (od-bore)*.1275,
                     [width*.125, width*.875])
    return p


def drawn_cup(bore, od, width):
    # In an HK bearing the shaft runs directly on the needles.
    p = Part(Bore=bore, OuterDiameter=od, Width=width,
             RollerDiameter='(OuterDiameter - Bore) * 0.365', Pitch='Bore + RollerDiameter',
             TrackRadius='Pitch/2 + RollerDiameter * 0.512',
             LipRadius='Pitch/2 - RollerDiameter * 0.33', LipWidth='Width * 0.055',
             EndGap='Width * 0.10', WindowPlay='Width * 0.014', EdgeBreak='RollerDiameter * 0.10')
    outer_ring(p, 'Drawn cup')
    radius = (od-bore)*.1825
    cage_and_rollers(p, 'Needle', '#606b7c', bore/2+radius, radius, [width*.10, width*.90])
    return p


if __name__ == '__main__':
    from bearing_series import build_series
    families = {NU: (NU_ROWS, cylindrical), HK: (HK_ROWS, drawn_cup)}
    for slug in sys.argv[1:] or families:
        build_series(slug, *families[slug])

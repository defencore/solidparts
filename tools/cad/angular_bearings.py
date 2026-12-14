"""Build 72-series angular contact and 12-series self-aligning ball bearings."""
import argparse

from hardware import profile
from motion import BRONZE, CHROME, STEEL, Part


# Both series use these boundary dimensions. The suffix identifies the bore.
# Suffix, bore diameter, housing diameter and width in millimetres.
SIZES = [
    ('04', 20, 47, 14), ('00', 10, 30, 9), ('01', 12, 32, 10), ('02', 15, 35, 11),
    ('03', 17, 40, 12), ('05', 25, 52, 15), ('06', 30, 62, 16), ('07', 35, 72, 17),
    ('08', 40, 80, 18), ('09', 45, 85, 19), ('10', 50, 90, 20), ('12', 60, 110, 22),
    ('14', 70, 125, 24), ('16', 80, 140, 26), ('20', 100, 180, 34),
]


def race(part, name, section):
    # XZ profile coordinates increase down the bearing axis, opposite world Z.
    part.steps.extend(profile(name + ' section', section))
    part.add('solid.revolve', name='Turn ' + name, axis='Z', operation='new', body_name=name)


def rolling_elements(part, count, centers, depth, start, color):
    part.cylinder('Retainer blank', 'Pitch + BallDiameter * 0.32', depth, start, body_name='Cage')
    part.bore('Width', 'Pitch - BallDiameter * 0.32', targets=['Cage'])
    for label, center in centers:
        seat = label + ' pocket'
        part.add('solid.sphere', name=seat, operation='cut', center=center,
                 diameter='BallDiameter * 1.045', targets=['Cage'])
        part.add('solid.pattern.circular', name=label + ' pockets', features=[seat], axis='Z',
                 count=count)
    part.finish('Cage', color)
    for label, center in centers:
        part.add('solid.sphere', name=label + ' element', diameter='BallDiameter', center=center,
                 operation='new', body_name=label + ' 1')
        part.add('solid.pattern.circular', name=label + ' array', axis='Z', count=count,
                 bodies=[label + ' 1'], body_name_template=label + ' {i}', body_name_start=2)
        part.finish([f'{label} {i}' for i in range(1, count + 1)], CHROME, .14)


def angular(bore, od, width):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, Pitch='(Bore + OuterDiameter)/2',
             BallDiameter='Width * 0.61', EdgeBreak='Width * 0.032',
             RadialShift='BallDiameter * 0.045 * cos(40 deg)',
             AxialShift='BallDiameter * 0.045 * sin(40 deg)')
    # The high shoulders oppose one another. The displaced torus centers define
    # the contact line, leaving a small visible clearance to the rolling elements.
    race(p, 'Inner ring', [
        ['Bore/2 + EdgeBreak', 0], ['Pitch/2 - BallDiameter * 0.22 - EdgeBreak', 0],
        ['Pitch/2 - BallDiameter * 0.22', '-EdgeBreak'],
        ['Pitch/2 - BallDiameter * 0.22', '-Width/2'],
        ['Pitch/2 - BallDiameter * 0.49', '-Width/2'],
        ['Pitch/2 - BallDiameter * 0.54', '-Width * 0.67'],
        ['Pitch/2 - BallDiameter * 0.54', 'EdgeBreak - Width'],
        ['Pitch/2 - BallDiameter * 0.54 - EdgeBreak', '-Width'],
        ['Bore/2 + EdgeBreak', '-Width'], ['Bore/2', 'EdgeBreak - Width'],
        ['Bore/2', '-EdgeBreak'],
    ])
    p.add('solid.torus', name='Inner raceway', operation='cut', major='Pitch/2 + RadialShift',
          minor='BallDiameter * 0.55', center=[0, 0, 'Width/2 + AxialShift'], targets=['Inner ring'])
    race(p, 'Outer ring', [
        ['OuterDiameter/2 - EdgeBreak', 0], ['OuterDiameter/2', '-EdgeBreak'],
        ['OuterDiameter/2', 'EdgeBreak - Width'], ['OuterDiameter/2 - EdgeBreak', '-Width'],
        ['Pitch/2 + BallDiameter * 0.22 + EdgeBreak', '-Width'],
        ['Pitch/2 + BallDiameter * 0.22', 'EdgeBreak - Width'],
        ['Pitch/2 + BallDiameter * 0.22', '-Width/2'],
        ['Pitch/2 + BallDiameter * 0.49', '-Width/2'],
        ['Pitch/2 + BallDiameter * 0.54', '-Width * 0.33'],
        ['Pitch/2 + BallDiameter * 0.54', '-EdgeBreak'],
        ['Pitch/2 + BallDiameter * 0.54 + EdgeBreak', 0],
    ])
    p.add('solid.torus', name='Outer raceway', operation='cut', major='Pitch/2 - RadialShift',
          minor='BallDiameter * 0.55', center=[0, 0, 'Width/2 - AxialShift'], targets=['Outer ring'])
    p.finish(['Inner ring', 'Outer ring'], STEEL)
    rolling_elements(p, 10, [('Ball', ['Pitch/2', 0, 'Width/2'])],
                     'BallDiameter * 0.69', 'Width/2 - BallDiameter * 0.64', BRONZE)
    return p


def self_aligning(bore, od, width):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, Pitch='(Bore + OuterDiameter)/2',
             BallDiameter='Width * 0.40', EdgeBreak='Width * 0.035', RowSpacing='Width * 0.48',
             TrackDiameter='sqrt(Pitch * Pitch + RowSpacing * RowSpacing) + BallDiameter * 1.02',
             LandDiameter='Pitch - BallDiameter * 0.48')
    # Both rows share a spherical surface centered on the bearing axis.
    race(p, 'Outer ring', [
        ['Pitch/2', 0], ['OuterDiameter/2 - EdgeBreak', 0], ['OuterDiameter/2', '-EdgeBreak'],
        ['OuterDiameter/2', 'EdgeBreak - Width'], ['OuterDiameter/2 - EdgeBreak', '-Width'],
        ['Pitch/2', '-Width'],
    ])
    p.add('solid.sphere', name='Spherical outer raceway', diameter='TrackDiameter',
          center=[0, 0, 'Width/2'], operation='cut', targets=['Outer ring'])
    race(p, 'Inner ring', [
        ['Bore/2 + EdgeBreak', 0], ['LandDiameter/2 - EdgeBreak', 0], ['LandDiameter/2', '-EdgeBreak'],
        ['LandDiameter/2', 'EdgeBreak - Width'], ['LandDiameter/2 - EdgeBreak', '-Width'],
        ['Bore/2 + EdgeBreak', '-Width'], ['Bore/2', 'EdgeBreak - Width'], ['Bore/2', '-EdgeBreak'],
    ])
    count = 14
    # Index one row by half a ball pitch.
    centers = [('Lower ball', ['Pitch/2', 0, '(Width - RowSpacing)/2']),
               ('Upper ball', [f'Pitch/2 * cos(180 deg / {count})', f'Pitch/2 * sin(180 deg / {count})',
                               '(Width + RowSpacing)/2'])]
    for label, center in centers:
        p.add('solid.torus', name=label + ' raceway', operation='cut', major='Pitch/2',
              minor='BallDiameter * 0.51', center=[0, 0, center[2]], targets=['Inner ring'])
    p.finish(['Outer ring', 'Inner ring'], STEEL)
    rolling_elements(p, count, centers, 'Width * 0.64', 'Width * 0.18', '#61738c')
    return p


FAMILIES = {
    'angular-contact-bearing': ('72', angular, {
        'Ball rows': '1', 'Cage': 'Bronze', 'Contact angle (model)': '40°'}),
    'self-aligning-ball-bearing': ('12', self_aligning, {
        'Ball rows': '2', 'Cage': 'Steel', 'Outer raceway': 'Spherical'}),
}

if __name__ == '__main__':
    from bearing_series import build_series

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('families', nargs='*')
    args = parser.parse_args()
    for slug in args.families or FAMILIES:
        if slug not in FAMILIES:
            parser.error(f'Unknown bearing family {slug}')
        prefix, make, specs = FAMILIES[slug]
        rows = [(prefix + suffix, d, outer, b) for suffix, d, outer, b in SIZES]
        build_series(slug, rows, make, extra_specs=specs)

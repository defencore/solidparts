"""Build LM linear bushings and GE spherical plain bearings in SolidCraft."""
import argparse

from hardware import profile
from motion import CHROME, STEEL, Part

LM = 'linear-ball-bearing'
GE = 'spherical-plain-bearing'

# Shaft, OD, overall length, span across the outer groove flanks, groove width, root OD.
LINEAR = [
    (8, 15, 24, 17.5, 1.1, 14.3),
    (5, 10, 15, 10.2, 1.1, 9.6), (6, 12, 19, 13.5, 1.1, 11.5),
    (10, 19, 29, 22, 1.3, 18), (12, 21, 30, 23, 1.3, 20),
    (13, 23, 32, 23, 1.3, 22), (16, 28, 37, 26.5, 1.6, 27),
    (20, 32, 42, 30.5, 1.6, 30.5), (25, 40, 59, 41, 1.85, 38),
    (30, 45, 64, 44.5, 1.85, 43), (35, 52, 70, 49.5, 2.1, 49),
    (40, 60, 80, 60.5, 2.1, 57), (50, 80, 100, 74, 2.6, 76.5),
    (60, 90, 110, 85, 3.15, 86.5), (80, 120, 140, 105.5, 4.15, 116),
    (100, 150, 175, 125.5, 4.15, 145),
]

# Bore, OD, inner ring width B, outer ring width C, spherical contact diameter dk.
SPHERICAL = [
    (20, 35, 16, 12, 29),
    (5, 14, 6, 4, 10), (6, 14, 6, 4, 10), (8, 16, 8, 5, 13),
    (10, 19, 9, 6, 16), (12, 22, 10, 7, 18), (15, 26, 12, 9, 22),
    (17, 30, 14, 10, 25), (25, 42, 20, 16, 35.5), (30, 47, 22, 18, 40.7),
    (35, 55, 25, 20, 47), (40, 62, 28, 22, 53), (45, 68, 32, 25, 60),
    (50, 75, 35, 28, 66), (60, 90, 44, 36, 80), (70, 105, 49, 40, 92),
    (80, 120, 55, 45, 105), (90, 130, 60, 50, 115), (100, 150, 70, 55, 130),
    (110, 160, 70, 55, 140), (120, 180, 85, 70, 160),
]


def polymer(p, bodies, name, color, density):
    p.add('material.create', name=name, density_g_cm3=density, color=color)
    p.add('material.assign', bodies=bodies, material=name)
    p.add('appearance.assign', bodies=bodies, color=color,
          pbr=dict(metallic=.04, roughness=.64, dielectric_ior=1.5))


def linear_blank(bore, od, width, **sleeve):
    return Part(Bore=bore, OuterDiameter=od, Width=width, **sleeve,
                BallDia='(OuterDiameter - Bore) * 0.22', TrackRadius='Bore / 2 + BallDia * 1.02',
                EdgeBreak='BallDia * 0.15')


def linear(bore, od, width, GrooveSpacing, GrooveWidth, GrooveDiameter):
    p = linear_blank(bore, od, width, GrooveSpacing=GrooveSpacing, GrooveWidth=GrooveWidth,
                     GrooveDiameter=GrooveDiameter, GrooveInset='(Width - GrooveSpacing) / 2')
    # Revolve the complete turned section so both grooves track length changes.
    outer = 'OuterDiameter/2'
    root = 'GrooveDiameter/2'
    p.steps.extend(profile('Sleeve section', [
        ['TrackRadius', 0], ['OuterDiameter/2 - EdgeBreak', 0], [outer, '-EdgeBreak'],
        [outer, '-GrooveInset'], [root, '-GrooveInset'],
        [root, '-GrooveInset - GrooveWidth'], [outer, '-GrooveInset - GrooveWidth'],
        [outer, 'GrooveInset + GrooveWidth - Width'], [root, 'GrooveInset + GrooveWidth - Width'],
        [root, 'GrooveInset - Width'], [outer, 'GrooveInset - Width'],
        [outer, 'EdgeBreak - Width'], ['OuterDiameter/2 - EdgeBreak', '-Width'], ['TrackRadius', '-Width'],
    ]))
    p.add('solid.revolve', name='Grooved steel sleeve', axis='Z', body_name='Sleeve')
    p.finish('Sleeve', STEEL, .27)
    add_linear_internals(p)
    return p


def add_linear_internals(p):
    # Both wipers are slightly recessed. Their lips locate the nominal shaft.
    for name, z in [('Front wiper', 'Width * 0.01'), ('Rear wiper', 'Width * 0.93')]:
        p.cylinder(name + ' blank', 'Bore + 2 * BallDia', 'Width * 0.06', z, body_name=name)
        p.bore('Width', targets=[name])
    polymer(p, ['Front wiper', 'Rear wiper'], 'Wiper compound', '#252932', 1.2)

    p.cylinder('Guide blank', 'Bore + 1.8 * BallDia', 'Width * 0.85', 'Width * 0.075', body_name='Guide')
    p.bore('Width', 'Bore + 0.22 * BallDia', targets=['Guide'])
    p.add('solid.box', name='Axial ball window', operation='cut', targets=['Guide'],
          length='BallDia * 1.2', width='BallDia * 1.08', height='Width * 0.81',
          corner=['Bore/2', '-BallDia * 0.54', 'Width * 0.095'])
    p.add('solid.pattern.circular', name='Four axial windows', features=['Axial ball window'], axis='Z', count=4)
    polymer(p, ['Guide'], 'Polymer ball guide', '#687481', 1.15)

    # Four representative loaded tracks, with no simulated return circuit.
    p.add('solid.sphere', name='Rolling element', operation='new', body_name='Ball 1',
          center=['(Bore + BallDia) / 2', 0, 'Width * 0.11 + BallDia / 2'], diameter='BallDia')
    p.add('solid.pattern.rectangular', name='Axial track', bodies=['Ball 1'], dir1=[0, 0, 1],
          count1=6, spacing1='(Width * 0.78 - BallDia) / 5',
          body_name_template='Ball {i}', body_name_start=2)
    p.add('solid.pattern.circular', name='Four ball tracks', bodies=[f'Ball {i}' for i in range(1, 7)],
          axis='Z', count=4, body_name_template='Ball {i}', body_name_start=7)
    p.finish([f'Ball {i}' for i in range(1, 25)], CHROME, .15)


def spherical(bore, od, width, RingWidth, SphereDiameter):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, RingWidth=RingWidth,
             SphereDiameter=SphereDiameter, EdgeBreak='(OuterDiameter - Bore) * 0.03',
             RunningGap='(OuterDiameter - Bore) * 0.002')
    center = [0, 0, 'Width / 2']
    p.cylinder('Inner ring blank', 'OuterDiameter', 'Width', body_name='Inner ring')
    p.add('solid.sphere', name='Convex land', operation='intersect', targets=['Inner ring'],
          diameter='SphereDiameter', center=center)
    p.bore('Width', targets=['Inner ring'])
    p.chamfer('Bore relief', [(bore, 0), (bore, width)])
    p.finish('Inner ring', CHROME, .20)
    p.cylinder('Housing ring', 'OuterDiameter', 'RingWidth', '(Width - RingWidth)/2', body_name='Outer ring')
    p.add('solid.sphere', name='Concave seat', operation='cut', targets=['Outer ring'],
          diameter='SphereDiameter + 2 * RunningGap', center=center)
    p.chamfer('Housing relief', [(od, (width - RingWidth)/2), (od, (width + RingWidth)/2)])
    p.finish('Outer ring', '#687686', .36)
    return p


if __name__ == '__main__':
    from bearing_series import build_series

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slugs', nargs='*')
    for slug in parser.parse_args().slugs or [LM, GE]:
        if slug == LM:
            rows = [(f'LM{d}UU', d, od, length, dict(GrooveSpacing=b, GrooveWidth=w, GrooveDiameter=root))
                    for d, od, length, b, w, root in LINEAR]
            build_series(slug, rows, linear, extra_specs={'Seals': 'Two end wipers', 'Guide': 'Polymer'})
        elif slug == GE:
            rows = [(f'GE{d}E' + ('S' if d >= 15 else ''), d, od, width, dict(RingWidth=c, SphereDiameter=dk))
                    for d, od, width, c, dk in SPHERICAL]
            build_series(slug, rows, spherical, seat_depth='RingWidth', extra_specs={'Sliding pair': 'Steel on steel'})
        else:
            parser.error(f'Unknown bearing family {slug}')

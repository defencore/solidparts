"""Parametric single-row bearings, with open, sealed and shielded versions."""
from functools import partial
import sys

from ball_sizes import CLOSED, MINIS, RADIAL, THIN
from bearing_series import build_series
from motion import BRONZE, CHROME, STEEL, Part


def covers(p, closure):
    sealed = closure == '2RS'
    face = 'Seal' if sealed else 'Shield'
    color = '#253344' if sealed else '#9da9ba'
    if sealed:
        p.add('material.create', name='Seal rubber', density_g_cm3=1.2, color=color)
    for side, z in [('Lower', 'Width * 0.025'), ('Upper', 'Width * 0.925')]:
        label = f'{side} {face}'
        p.cylinder(label + ' blank', 'OuterRace - BallDiameter * 0.024', 'Width * 0.05', z,
                   body_name=label)
        gap = '0.025' if sealed else '0.095'
        p.bore('Width', 'InnerRace + BallDiameter * ' + gap, targets=[label])
        p.add('solid.torus', name=label + ' annular relief', operation='cut', targets=[label],
              major='Pitch/2 + BallDiameter * 0.14', minor='Width * 0.018',
              center=[0, 0, 'Width * 0.025' if side == 'Lower' else 'Width * 0.975'])
        p.add('material.assign', bodies=[label], material='Seal rubber' if sealed else 'Steel')
        p.add('appearance.assign', bodies=[label], color=color,
              pbr=dict(metallic=.04 if sealed else .90, roughness=.54 if sealed else .28, dielectric_ior=1.5))


def bearing(bore, od, width, closure='open', flange=None):
    p = Part(Bore=bore, OuterDiameter=od, Width=width, BallDiameter='min((OuterDiameter - Bore) * 0.28, Width * 0.6)',
             Pitch='(OuterDiameter + Bore) / 2', InnerRace='Pitch - BallDiameter * 0.64',
             OuterRace='Pitch + BallDiameter * 0.64', EdgeBreak='Width * 0.04')
    p.add('parameters.add', name='BallCount', unit='',
          expression='max(5, min(30, floor(0.77 * pi * Pitch / BallDiameter)))')
    pitch = (od + bore)/2
    ball = min((od-bore)*.28, width*.6)
    p.cylinder('Inner race blank', 'InnerRace', 'Width', body_name='Inner race')
    p.bore('Width')
    p.chamfer('Shaft lead-ins', [(d, z) for d in (bore, pitch-ball*.64) for z in (0, width)])
    if flange:
        diameter, thickness = flange
        p.add('parameters.add', name='FlangeDiameter', expression=f'{diameter:g} mm')
        p.add('parameters.add', name='FlangeThickness', expression=f'{thickness:g} mm')
        p.cylinder('Outer race blank', 'OuterDiameter', 'Width - FlangeThickness', body_name='Outer race')
        p.cylinder('Locating flange', 'FlangeDiameter', 'FlangeThickness', 'Width - FlangeThickness',
                   'join', targets=['Outer race'])
        rims = [(od, 0), (diameter, width - thickness), (diameter, width)]
    else:
        p.cylinder('Outer race blank', 'OuterDiameter', 'Width', body_name='Outer race')
        rims = [(od, 0), (od, width)]
    p.bore('Width', 'OuterRace', targets=['Outer race'])
    p.chamfer('Housing lead-ins', rims + [(pitch+ball*.64, z) for z in (0, width)])
    p.add('solid.torus', name='Groove both races', operation='cut', major='Pitch / 2',
          minor='BallDiameter * 0.51', center=[0, 0, 'Width / 2'])
    p.finish(['Inner race', 'Outer race'], STEEL)
    p.cylinder('Retainer blank', 'Pitch + BallDiameter * 0.47', 'BallDiameter * 0.72',
               'Width / 2 - BallDiameter * 0.64', body_name='Bronze cage')
    p.bore('Width', 'Pitch - BallDiameter * 0.47', targets=['Bronze cage'])
    p.chamfer('Retainer deburr', [(pitch+i*ball*.47, width/2+j*ball)
                                 for i in (-1, 1) for j in (-.64, .08)], 'BallDiameter * 0.04')
    center = ['Pitch / 2', 0, 'Width / 2']
    p.add('solid.sphere', name='Ball pocket', operation='cut', center=center,
          diameter='BallDiameter * 1.045', targets=['Bronze cage'])
    p.add('solid.pattern.circular', name='Pocket array', features=['Ball pocket'], axis='Z', count='BallCount')
    p.finish('Bronze cage', BRONZE)
    p.add('solid.sphere', name='Rolling element', operation='new', center=center,
          diameter='BallDiameter', body_name='Ball 1')
    p.finish('Ball 1', CHROME, .14)
    p.add('solid.pattern.circular', name='Rolling elements', bodies=['Ball 1'], axis='Z',
          count='BallCount', body_name_template='Ball {i}', body_name_start=2)
    if closure != 'open':
        covers(p, closure)
    return p


# Preserve the existing 608 model URL and the 6000–6002 variant URLs.
FAMILIES = {
    'ball-bearing': ([MINIS[0], *RADIAL], 'open'),
    'miniature-ball-bearing': (MINIS[1:], 'open'),
    'thin-section-bearing': (THIN, 'open'),
    'sealed-ball-bearing': (CLOSED, '2RS'),
    'shielded-ball-bearing': (CLOSED, 'ZZ'),
}


def generate_radial(slug):
    rows, closure = FAMILIES[slug]
    if closure != 'open':
        rows = [(code + '-' + closure, d, od, w) for code, d, od, w in rows]
    cover = {'open': 'Open', '2RS': 'Two rubber seals', 'ZZ': 'Two steel shields'}[closure]
    build_series(slug, rows, partial(bearing, closure=closure),
                 extra_specs={'Cage': 'Bronze', 'Closure': cover})


if __name__ == '__main__':
    for slug in sys.argv[1:] or FAMILIES:
        generate_radial(slug)

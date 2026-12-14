"""Build editable LMF…UU round-flange linear bearings and their housing bores."""
from bearing_series import build_series
from hardware import profile
from motion import STEEL
from special_bearings import add_linear_internals, linear_blank

SLUG = 'flanged-linear-bearing'

# Shaft, sleeve OD, overall length, flange OD and thickness, bolt circle,
# clearance diameter, counterbore diameter and depth. Nominal millimetres.
SIZES = [
    (8, 15, 24, 32, 5, 24, 3.4, 6.5, 3.3),
    (6, 12, 19, 28, 5, 20, 3.4, 6.5, 3.3),
    (10, 19, 29, 40, 6, 29, 4.5, 8, 4.4),
    (12, 21, 30, 42, 6, 32, 4.5, 8, 4.4),
    (13, 23, 32, 43, 6, 33, 4.5, 8, 4.4),
    (16, 28, 37, 48, 6, 38, 4.5, 8, 4.4),
    (20, 32, 42, 54, 8, 43, 5.5, 9.5, 5.4),
    (25, 40, 59, 62, 8, 51, 5.5, 9.5, 5.4),
    (30, 45, 64, 74, 10, 60, 6.6, 11, 6.5),
    (35, 52, 70, 82, 10, 67, 6.6, 11, 6.5),
    (40, 60, 80, 96, 13, 78, 9, 14, 8.6),
    (50, 80, 100, 116, 13, 98, 9, 14, 8.6),
    (60, 90, 110, 134, 18, 112, 11, 17.5, 10.8),
]


def geometry(bore, od, width, **mount):
    p = linear_blank(bore, od, width, **mount, SleeveLength='Width - FlangeThickness')
    # The housing tool and the unflanged end both start at Z = 0.
    p.steps.extend(profile('Flanged sleeve section', [
        ['TrackRadius', 0], ['OuterDiameter/2 - EdgeBreak', 0],
        ['OuterDiameter/2', '-EdgeBreak'], ['OuterDiameter/2', '-SleeveLength'],
        ['FlangeDiameter/2 - EdgeBreak', '-SleeveLength'],
        ['FlangeDiameter/2', '-SleeveLength - EdgeBreak'],
        ['FlangeDiameter/2', 'EdgeBreak - Width'],
        ['FlangeDiameter/2 - EdgeBreak', '-Width'], ['TrackRadius', '-Width'],
    ]))
    p.add('solid.revolve', name='Turn flanged sleeve', axis='Z', body_name='Sleeve')
    p.add('solid.hole', name='Mounting hole', type='counterbore',
          diameter='HoleDiameter', cb_diameter='CounterboreDiameter', cb_depth='CounterboreDepth',
          position=['BoltCircle/2', 0, 'Width'])
    p.add('solid.pattern.circular', name='Four mounting holes', features=['Mounting hole'],
          axis='Z', count=4)
    p.finish('Sleeve', STEEL, .27)
    add_linear_internals(p)
    return p


if __name__ == '__main__':
    rows = []
    for d, od, length, flange, thick, circle, hole, cb, depth in SIZES:
        assert 0 < depth < thick < length and 0 < hole < cb
        assert od + cb < circle < flange - cb
        mount = dict(FlangeDiameter=flange, FlangeThickness=thick, BoltCircle=circle,
                     HoleDiameter=hole, CounterboreDiameter=cb, CounterboreDepth=depth)
        rows.append((f'LMF{d}UU', d, od, length, mount))
    build_series(SLUG, rows, geometry, seat_depth='Width - FlangeThickness',
                 extra_specs={'Mounting holes': '4 at 90°', 'Seals': 'Two end wipers', 'Guide': 'Polymer'})

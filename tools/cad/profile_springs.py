"""Compression springs with a smooth transition between end and center diameters."""
from math import pi
import sys

from component import build
from hardware import mm
from motion import Part, ROOT, run

# Wire, narrow and wide centerline diameters, turns, free length (in mm apart from turns).
SIZES = [(1.2, 9, 16, 6, 24), (.6, 5, 8, 4, 10), (1, 7, 12, 5, 18), (2, 16, 26, 7, 42)]
TYPES = {
    'barrel-spring': (
        'Barrel compression spring',
        'Narrow end coils with a wider middle and two plain open ends.',
        'Locate the ends in small pockets where the middle of the spring has more radial space.',
        ['barrel spring', 'convex spring', 'бочкоподібна пружина', 'пружина стиску', 'пружина стиснення']),
    'hourglass-spring': (
        'Hourglass compression spring',
        'Wide end coils with a narrow waist and two plain open ends.',
        'Use broad end seats while keeping clearance around the middle of the spring.',
        ['hourglass spring', 'concave spring', 'waisted spring', 'двоконусна пружина',
         'пружина пісочний годинник', 'пружина стиску', 'пружина стиснення']),
}


def geometry(d):
    p = Part()
    for key, value in d.items():
        p.add('parameters.add', name=key, expression=str(value), unit='' if key == 'Turns' else 'mm')
    p.add('sketch.create', name='Variable diameter helix', plane='XY')
    p.add('sketch.options', sketch_3d=True)
    # The cosine has zero slope at both ends and at the middle of the winding.
    radius = '(EndDiameter + MeanDiameter + (EndDiameter - MeanDiameter)*cos(360 deg*t))/4'
    p.add('sketch.equation_curve', x=radius + '*cos(360 deg*Turns*t)',
          y=radius + '*sin(360 deg*Turns*t)', z='WireDiameter/2 + (FreeLength - WireDiameter)*t',
          start=0, end=1, tolerance=.025)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('sketch.create', name='Wire', plane='XZ')
    p.add('sketch.circle.center', center=['EndDiameter/2', '-WireDiameter/2'], diameter='WireDiameter')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.sweep', name='Wind the wire', body_name='Spring', sketch='Wire',
          path_sketch='Variable diameter helix', path=['w1'], orientation=[0, 0, 1])
    p.finish('Spring', '#8c9caf', .26)
    p.add('browser.visibility', items=['Variable diameter helix', 'Wire'], visible=False)
    return p


def make_rows(slug):
    for wire, narrow, wide, turns, length in SIZES:
        center, end = (wide, narrow) if slug == 'barrel-spring' else (narrow, wide)
        assert narrow > wire and length > wire * (turns + 1)
        yield dict(WireDiameter=wire, MeanDiameter=center, EndDiameter=end, Turns=turns, FreeLength=length)


def specs(d):
    return {'Material': 'Steel', 'Ends': 'Plain open',
            'Axial pitch': mm((d['FreeLength'] - d['WireDiameter'])/d['Turns'])}


def seat(d):
    wire = d['WireDiameter']
    diameters = d['EndDiameter'], d['MeanDiameter']
    return {'Outside diameter at ends': mm(d['EndDiameter'] + wire),
            'Largest outside diameter': mm(max(diameters) + wire),
            'Smallest inside diameter': mm(min(diameters) - wire)}


def verify_edit(slug, d):
    changed = dict(WireDiameter=d['WireDiameter'] * .9, Turns=d['Turns'] + .25,
                   FreeLength=d['FreeLength'] * 1.05, EndDiameter=d['EndDiameter'] * 1.15,
                   MeanDiameter=d['MeanDiameter'] * .95)
    p = Part()
    p.add('inspect.measure')
    p.add('parameters.change', changes={k: f'{v:g}' if k == 'Turns' else mm(v)
                                        for k, v in changed.items()})
    p.add('inspect.measure')
    initial, edit, final = run(p.steps, '--in', ROOT / 'springs' / slug / 'model.sc')
    assert not edit['errors'], edit
    for values, report in [(d, initial), (changed, final)]:
        body, = report['bodies']
        assert body['closed']
        height = body['bbox']['max'][2] - body['bbox']['min'][2]
        assert abs(height - values['FreeLength']) < .04
        # Projected winding length uses the mean of the two extreme diameters.
        length = pi * values['Turns'] * (values['EndDiameter'] + values['MeanDiameter']) / 2
        reference = pi * (values['WireDiameter'] / 2)**2 * length
        assert abs(body['volume_mm3'] / reference - 1) < .035


def generate(slug):
    name, description, application, keywords = TYPES[slug]
    rows = list(make_rows(slug))
    build('motion/springs', slug, name, geometry, rows, source='Custom', family='spring',
          description=description, application=application, keywords=keywords, specs=specs, seat=seat,
          principle='MeanDiameter sets the center coil. EndDiameter sets both end coils. Each diameter runs through the wire centerline. Keep the axial pitch greater than the wire diameter.',
          options={'Wire diameter': 'WireDiameter', 'Mean diameter': 'MeanDiameter',
                   'End diameter': 'EndDiameter', 'Turns': 'Turns', 'Free length': 'FreeLength'},
          units={'Turns': ''}, notes={
              'WireDiameter': 'Round wire diameter. Keep it smaller than the axial pitch.',
              'MeanDiameter': 'Wire centerline diameter halfway along the spring.',
              'EndDiameter': 'Wire centerline diameter at both ends.',
              'Turns': 'Number of turns along the entire winding.',
              'FreeLength': 'Unloaded length including both wire ends.'})
    verify_edit(slug, rows[0])


if __name__ == '__main__':
    for slug in sys.argv[1:] or TYPES:
        generate(slug)

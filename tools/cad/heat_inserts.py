"""Regenerate the brass inserts with python3 tools/cad/heat_inserts.py [slug ...]."""
import sys
from math import isclose

from component import build
from configure_pairs import read
from hardware import CATALOG, mm
from motion import Part, run
from threaded_parts import BRASS, designation, thread


PITCH = {2: .4, 2.5: .45, 3: .5, 4: .7, 5: .8, 6: 1}
BODY = 'Heat-set insert'


def band(p, name, start, span, diameter='Outside', hand=0):
    """A serrated cross section, swept with a constant angular rate or extruded."""
    section, line = name + ' profile', name + ' path'
    p.add('sketch.create', name=section, plane='XY', offset=start)
    points = []
    # The root stays just outside the pilot cylinder along the full tooth.
    for k in range(32):
        angle = f'{k * 11.25:g} deg'
        size = f'(PilotDiameter + 0.15 * ({diameter} - PilotDiameter))' if k % 2 else diameter
        points.append([f'{size}/2*cos({angle})', f'{size}/2*sin({angle})'])
    p.add('sketch.line', points=points, closed=True, infer=False)
    p.add('sketch.finish')
    if hand:
        # SolidCraft maps the upward Z axis to negative Y in an XZ sketch.
        p.add('sketch.create', name=line, plane='XZ')
        p.add('sketch.line', points=[[0, f'-({start})'], [0, f'-({start}) - ({span})']], infer=False)
        p.add('sketch.finish')
        p.add('solid.sweep', name=name, sketch=section, path_sketch=line, path=['l1'],
              twist=f'{2 * hand} * ({span}) / {diameter} * tan(KnurlAngle) * 1 rad', operation='join')
        p.add('browser.visibility', items=[line, section], visible=False)
    else:
        p.add('solid.extrude', name=name, sketch=section, distance=span, operation='join')
        p.add('browser.visibility', items=[section], visible=False)


def insert(d):
    angle = d.get('KnurlAngle')
    p = Part(**{key: v for key, v in d.items() if key != 'KnurlAngle'})
    if angle:
        p.add('parameters.add', name='KnurlAngle', expression=f'{angle:g} deg', unit='deg')
    p.cylinder('Lead and core', 'PilotDiameter', 'Length', body_name=BODY)
    if 'FlangeDiameter' in d:
        band(p, 'Straight knurl', 'Lead', 'Length - FlangeHeight - Lead - Relief')
        p.cylinder('Stop flange', 'FlangeDiameter', 'FlangeHeight', 'Length - FlangeHeight', 'join')
    elif 'Waist' in d:
        p.add('parameters.add', name='BandLength', expression='(Length - Lead - Waist)/2', unit='mm')
        band(p, 'Lower knurl', 'Lead', 'BandLength',
             diameter='LowerDiameter' if 'LowerDiameter' in d else 'Outside', hand=1 if angle else 0)
        band(p, 'Upper knurl', 'Length - BandLength', 'BandLength', hand=-1 if angle else 0)
    else:
        band(p, 'Single knurl', 'Lead', 'Length - Lead', hand=1)
    p.bore('Length', 'Nominal')
    thread(p, d['Nominal'], d['Length']/2)
    p.finish(BODY, BRASS, material='Brass')
    return p


def verify(folder):
    for path in [folder / 'model.sc', *sorted((folder / 'variants').glob('*.sc'))]:
        doc = read(path)
        d = {param['name']: float(param['expr'].split()[0]) for param in doc['params']
             if param['name'] in doc['favorites']}
        p = Part()
        p.add('model.threads')
        p.add('inspect.measure')
        if path.name == 'model.sc':
            p.add('parameters.change', changes={'Length': mm(d['Length'] + .35)})
            p.add('model.threads')
            p.add('inspect.measure')
        report, measure, *edited = run(p.steps, '--in', path)
        diameter = d.get('FlangeDiameter', d['Outside'])
        assert d['Nominal'] < d['PilotDiameter'] < d['Outside'] <= diameter
        if 'LowerDiameter' in d:
            assert d['PilotDiameter'] < d['LowerDiameter'] < d['Outside']
        if edited:
            assert not edited[0]['errors'], path
        for delta, info, result in [(0, report, measure)] + ([(.35, *edited[1:])] if edited else []):
            body, = result['bodies']
            assert body['closed'] and body['material'] == 'Brass', path
            length = d['Length'] + delta
            box = body['bbox']
            for actual, wanted in zip(box['max'] + box['min'],
                                      [diameter/2, diameter/2, length, -diameter/2, -diameter/2, 0]):
                assert isclose(actual, wanted, abs_tol=.001), (path, box)
            t, = info['threads']
            assert t['internal'] and t['hand'] == 'right' and t['designation'] == designation(d), path
            assert isclose(t['pitch'], PITCH[d['Nominal']]), path
            assert isclose(t['axis_point'][2] + t['start'], 0, abs_tol=.001), path
            assert isclose(t['end'] - t['start'], length, abs_tol=.001), path


def make(kind, title, extra, rows, description, application, principle, keywords):
    slug = kind + '-heat-set-insert'
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    fields = ('Nominal', 'Length', 'Outside', 'PilotDiameter', 'Lead', *extra)
    notes = {
        'Nominal': 'Metric thread diameter. Select a row to change the thread and body together.',
        'Length': 'Total end-to-end length, including any flange.',
        'Outside': 'Major diameter over the knurl tips.',
        'PilotDiameter': 'Diameter of the smooth lead. Keep larger than Nominal and smaller than the knurl.',
        'Lead': 'Axial length of the smooth starting pilot.',
        'Waist': 'Axial gap between the two bands. Leave room for both bands above Lead.',
        'KnurlAngle': 'Slope of the teeth to the axis, in degrees at the outside diameter.',
        'FlangeDiameter': 'Diameter of the stop. Keep larger than Outside.',
        'FlangeHeight': 'Thickness of the head measured from the seating face.',
        'Relief': 'Axial gap between the stop flange and the knurl.',
        'LowerDiameter': 'Lower band diameter. Keep between PilotDiameter and Outside.',
    }
    seat = {'Lead diameter': 'PilotDiameter', 'Lead length': 'Lead'}
    if 'FlangeHeight' in extra:
        seat.update({'Flange diameter': 'FlangeDiameter', 'Flange thickness': 'FlangeHeight',
                     'Below flange': lambda d: mm(d['Length'] - d['FlangeHeight'])})
    if 'LowerDiameter' in extra:
        seat['Lower band diameter'] = 'LowerDiameter'
    specs = {'Pitch': lambda d: mm(PITCH[d['Nominal']]), 'Material': 'Brass', 'Outside diameter': 'Outside'}
    if 'KnurlAngle' in extra:
        specs['Knurl angle'] = lambda d: f"{d['KnurlAngle']}°"
    build('fastening/inserts', slug, title + ' brass heat-set insert', insert,
          [dict(zip(fields, row, strict=True)) for row in rows],
          options={'Thread': designation, 'Length': 'Length'}, specs=specs, seat=seat,
          notes={k: notes[k] for k in fields}, units={'KnurlAngle': 'deg'},
          description=description, application=application, principle=principle,
          keywords=['heat set insert', 'threaded insert', 'knurled', '3D printing', 'printed parts',
                    'термовставка', 'термовтулка', 'латунна вставка', 'різьбова вставка', 'вплавна гайка',
                    'для 3д друку', *keywords])
    verify(CATALOG / 'inserts' / slug)


if __name__ == '__main__':
    # Nominal, total length, knurl diameter, pilot diameter and lead length,
    # followed by the family-specific control dimensions.
    make('opposed', 'Opposed-knurl', ('Waist', 'KnurlAngle'), [
        (3, 5.7, 4.6, 4, 1, 1.1, 25), (2, 4, 3.2, 2.8, .6, .8, 25),
        (2.5, 5, 3.8, 3.2, .8, 1, 25), (4, 8.1, 6.3, 5.5, 1.3, 1.6, 25),
        (5, 9.5, 7.1, 6.2, 1.5, 2, 25), (6, 12.7, 9.5, 8.2, 2, 2.5, 25)],
        'Two helically knurled bands run in opposite directions around a relieved waist.',
        'Place a reusable thread in a printed motor bracket, toolhead mount or housing.',
        'The two bands share KnurlAngle and turn in opposite directions. Waist sets the gap for displaced plastic.',
        ['double helical knurl', 'opposing', 'reverse knurl', 'зустрічна накатка', 'коса накатка'])
    make('short', 'Short', ('KnurlAngle',), [
        (3, 3, 4.5, 3.9, .6, 20), (2, 2.5, 3.2, 2.8, .5, 20),
        (2.5, 3, 3.8, 3.2, .6, 20), (4, 4, 6, 5.2, .8, 20),
        (5, 5, 7, 6.2, 1, 20), (6, 6, 8.5, 7.5, 1.2, 20)],
        'A low-profile sleeve with one sloping knurl and a smooth pilot for a shallow boss.',
        'Fit a thin printed cover or a compact sensor carrier where a longer insert would protrude.',
        'Lead sets the smooth portion at the entry end. The single band fills the remaining length. Check screw penetration in blind holes.',
        ['low profile', 'single knurl', 'shallow boss', 'коротка', 'низькопрофільна'])
    make('flanged', 'Flanged', ('FlangeDiameter', 'FlangeHeight', 'Relief'), [
        (3, 6, 4.6, 4, .9, 6.5, .7, .6), (2, 4, 3.2, 2.8, .6, 4.5, .5, .4),
        (2.5, 5, 3.8, 3.2, .7, 5.5, .6, .5), (4, 8, 6.3, 5.5, 1.2, 8.5, .9, .8),
        (5, 10, 7.1, 6.2, 1.5, 10, 1, 1), (6, 12, 9, 7.8, 1.8, 12, 1.2, 1.2)],
        'A wide stop flange above a straight knurl with a narrow relief under the flange.',
        'Set a repeatable seating depth in a printed panel or in a counterbored recess.',
        'Length includes the flange. Subtract FlangeHeight to find the depth below the seating face. Relief leaves space for displaced material.',
        ['headed insert', 'stop collar', 'фланцева', 'з буртиком', 'з фланцем'])
    make('stepped', 'Stepped', ('Waist', 'LowerDiameter'), [
        (3, 7, 5, 3.9, 1, 1.2, 4.5), (2, 5, 3.5, 2.7, .7, .9, 3.1),
        (2.5, 6, 4.2, 3.3, .8, 1, 3.8), (4, 9, 6.5, 5.3, 1.3, 1.5, 5.9),
        (5, 11, 7.6, 6.2, 1.5, 1.9, 6.9), (6, 13, 9.3, 7.6, 1.8, 2.2, 8.4)],
        'A long sleeve with two straight serrated bands of different diameters and a smooth waist.',
        'Use a stepped printed boss where the deeper section has less room for the insert.',
        'LowerDiameter controls the smaller band next to the smooth lead. Outside sets the top band. Both bands have equal length.',
        ['two stage', 'long insert', 'stepped knurl', 'довга', 'ступінчаста', 'двоступенева'])

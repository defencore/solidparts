"""Build metric joining and insert hardware with the SolidCraft CLI.

Run python3 tools/cad/threaded_parts.py [item-name ...] from the checkout.
"""
import sys
from math import isclose

from component import build
from configure_pairs import read, write
from hardware import CATALOG, hexagon, mm, profile
from iso_nuts import SIZES
from motion import Part, STEEL, run
from thread_controls import install

BRASS = '#d8aa64'


def designation(d):
    return f"M{d['Nominal']:g}"


def pitch(d):
    return mm(SIZES[d['Nominal']][0])


def thread(p, diameter, z, name='Metric thread', *, tip='both', **extra):
    # Automatic designation follows the diameter when a Config Table row changes.
    p.add('solid.thread', face=[diameter / 2, 0, z], name=name, modeled=True, tip=tip, **extra)


def rod(d):
    p = Part(**d)
    p.cylinder('Stock', 'Nominal', 'Length', body_name='Rod')
    thread(p, d['Nominal'], d['Length'] / 2)
    p.finish('Rod', STEEL)
    return p


def stud(d):
    p = Part(**d, Grip='Length - FirstThread - SecondThread')
    p.cylinder('Reduced shank', 'ShankDiameter', 'Grip', 'FirstThread', body_name='Stud')
    p.cylinder('Tapped part end', 'Nominal', 'FirstThread', 0, 'join')
    p.cylinder('Nut end', 'Nominal', 'SecondThread', 'Length - SecondThread', 'join')
    # Both ends are coaxial and have the same diameter. Anchor each thread
    # on its free end and limit its extent to just that journal.
    thread(p, d['Nominal'], d['FirstThread'] / 2, 'Mounting thread',
           tip='start', length='FirstThread', **{'from': [0, 0, 0]})
    thread(p, d['Nominal'], d['Length'] - d['SecondThread'] / 2, 'Nut thread',
           tip='start', length='SecondThread', **{'from': [0, 0, d['Length']]})
    p.finish('Stud', STEEL)
    return p


def coupling(d):
    p = Part(**d)
    p.steps.extend(hexagon('Wrench flats', 'Width'))
    p.add('solid.extrude', name='Hex bar', distance='Height', body_name='Coupling nut')
    p.bore('Height', 'Nominal')
    thread(p, d['Nominal'], d['Height'] / 2)
    p.finish('Coupling nut', STEEL)
    return p


def slot(d):
    p = Part(**d)
    p.add('solid.box', name='Square foot', length='Width', width='Width', height='BaseHeight',
          body_name='T-slot nut', corner=['-Width/2', '-Width/2', 0])
    p.add('solid.box', name='Sliding neck', operation='join', length='Width', width='NeckWidth',
          height='Height - BaseHeight', corner=['-Width/2', '-NeckWidth/2', 'BaseHeight'])
    p.bore('Height', 'Nominal')
    thread(p, d['Nominal'], d['Height'] / 2)
    p.finish('T-slot nut', '#555e68')
    return p


def standoff(d):
    p = Part(**d)
    p.steps.extend(hexagon('Wrench flats', 'Width'))
    p.add('solid.extrude', name='Hex pillar', distance='Length', body_name='Standoff')
    p.cylinder('Male end', 'Nominal', 'StudLength', '-StudLength', 'join')
    p.cylinder('Blind socket', 'Nominal', 'TapDepth + 1 mm', 'Length - TapDepth', 'cut')
    thread(p, d['Nominal'], -d['StudLength'] / 2, 'Male thread')
    thread(p, d['Nominal'], d['Length'] - d['TapDepth'] / 2, 'Female thread')
    p.finish('Standoff', BRASS, material='Brass')
    return p


def flutes(p, diameter, radius, height, count):
    p.add('solid.cylinder', name='Flute', radius=radius, height=f'{height} + 2 mm',
          operation='cut', base=[f'{diameter}/2', 0, -1])
    p.add('solid.pattern.circular', name='Straight flutes', features=['Flute'], axis='Z', count=count)


def thumb(d):
    p = Part()
    for key, value in d.items():
        p.add('parameters.add', name=key, expression=str(value), favorite=True,
              unit='' if key == 'FullThread' else 'mm')
    p.cylinder('Raised head', 'HeadDiameter', 'HeadHeight', body_name='Thumb screw')
    p.chamfer('Head rims', [(d['HeadDiameter'], z) for z in (0, d['HeadHeight'])], 'HeadHeight/9')
    flutes(p, 'HeadDiameter', 'HeadDiameter * 0.05', 'HeadHeight', 20)
    p.cylinder('Shank', 'Nominal', 'Length', '-Length', 'join')
    p.add('solid.thread', name='Metric thread', face=[d['Nominal'] / 2, 0, -d['Length'] * .8],
          length='Length', tip='start', modeled=True, ease_out='short')
    p.finish('Thumb screw', STEEL)
    return p


def heat(d):
    p = Part(**d, BandLength='(Length - Lead) * 0.4')
    p.cylinder('Pilot and core', 'PilotDiameter', 'Length', body_name='Heat-set insert')
    for name, z in [('Lower band', 'Lead'), ('Upper band', 'Length - BandLength')]:
        p.cylinder(name, 'Outside', 'BandLength', z, 'join')
    flutes(p, 'Outside', '(Outside - PilotDiameter) * 0.35', 'Length', 18)
    p.bore('Length', 'Nominal')
    thread(p, d['Nominal'], d['Length'] / 2)
    p.finish('Heat-set insert', BRASS, material='Brass')
    return p


def press(d):
    p = Part(**d, Step='Length / 4')
    points = [['Nominal / 2', 0], ['RootDiameter / 2', 0]]
    for i in range(4):
        points.extend([['Outside/2', f'-Step * {i + .7}'], ['Outside/2', f'-Step * {i + .8}'],
                       ['RootDiameter/2', f'-Step * {i + .8}'], ['RootDiameter/2', f'-Step * {i + 1}']])
    p.steps.extend(profile('Barbed section', points + [['Nominal/2', '-Length']]))
    p.add('solid.revolve', name='Four retaining ribs', axis='Z', body_name='Press-in insert')
    thread(p, d['Nominal'], d['Length'] / 2)
    p.finish('Press-in insert', BRASS, material='Brass')
    return p


def flanged(d):
    p = Part(**d)
    p.cylinder('Threaded sleeve', 'External', 'Length', body_name='Flanged insert')
    p.cylinder('Stop flange', 'FlangeDiameter', 'FlangeHeight', 'Length', 'join')
    p.bore('Length + FlangeHeight', 'Nominal')
    thread(p, d['External'], d['Length'] / 2, 'External metric thread')
    thread(p, d['Nominal'], d['Length'] / 2, 'Internal metric thread')
    p.add('solid.box', name='Drive slot', operation='cut', length='FlangeDiameter + 2 mm',
          width='Nominal / 3', height='FlangeHeight', corner=['-FlangeDiameter/2 - 1 mm',
          '-Nominal/6', 'Length + FlangeHeight/2'])
    p.finish('Flanged insert', STEEL)
    return p


def helical(d):
    # Approximate installed section. The wire has a diamond profile in an axial plane.
    p = Part(**d, MidRadius='Nominal/2 + 0.13 * Pitch', HalfWidth='Pitch * 0.39')
    p.steps.extend(profile('Wire section', [
        ['Nominal/2 - 0.54 * Pitch', '-HalfWidth'], ['MidRadius', 0],
        ['Nominal/2 + 0.80 * Pitch', '-HalfWidth'], ['MidRadius', '-2 * HalfWidth']]))
    p.add('solid.coil', name='Right-hand winding', sketch='Wire section', axis='Z',
          pitch='Pitch', height='Length - 2 * HalfWidth', clockwise=False, body_name='Wire insert')
    p.add('browser.visibility', items=['Wire section'], visible=False)
    p.finish('Wire insert', STEEL, material='Stainless Steel')
    return p


def generate(group, slug, name, make, rows, *, specs, **fields):
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    specs = {'Pitch': pitch, 'Material': 'Steel', **specs}
    notes = {'Nominal': 'Metric major diameter. Choose a row for the matching thread and body.'}
    notes.update(fields.pop('notes', {}))
    build('fastening/' + group, slug, name, make, rows, specs=specs, notes=notes, **fields)
    folder = CATALOG / group / slug
    for path in [folder / 'model.sc', *sorted((folder / 'variants').glob('*.sc'))]:
        doc = read(path)
        if make == thumb:
            install(doc, 'Length')
            write(path, doc)
        if make == helical:
            continue
        d = {p['name']: float(p['expr'].split()[0]) for p in doc['params']
             if p['name'] in rows[0]}
        check = Part()
        check.add('model.threads')
        if make == thumb:
            check.add('parameters.change', changes={'FullThread': '0'})
            check.add('model.threads')
        result, *edits = run(check.steps, '--in', path)
        actual = result['threads']
        nominal = d['Nominal']
        if make == stud:
            expected = [(False, nominal, d[key]) for key in ('FirstThread', 'SecondThread')]
        elif make == flanged:
            expected = [(False, d['External'], d['Length']), (True, nominal, d['Length'] + d['FlangeHeight'])]
        elif make == standoff:
            expected = [(False, nominal, d['StudLength']), (True, nominal, d['TapDepth'])]
        else:
            expected = [(make not in (rod, thumb), nominal, d['Height' if make in (slot, coupling) else 'Length'])]
        for t, (internal, diameter, extent) in zip(actual, expected, strict=True):
            assert t['internal'] == internal and t['designation'] == f'M{diameter:g}', (path, t)
            assert t['hand'] == 'right' and isclose(t['pitch'], SIZES[diameter][0]), (path, t)
            assert isclose(t['end'] - t['start'], extent, abs_tol=.001), (path, t)
        if edits:
            assert not edits[0]['errors']
            partial, = edits[1]['threads']
            assert isclose(partial['end'] - partial['start'], d['ThreadLength'], abs_tol=.001)


def main():
    size = {'Thread': designation, 'Length': 'Length'}
    generate('threaded-rods', 'threaded-rod', 'Fully threaded rod', rod,
             [dict(Nominal=d, Length=l) for d, l in [(6, 36), (4, 20), (5, 25), (8, 40), (10, 50)]],
             options=size, specs={}, seat={'Threaded length': 'Length'},
             description='Headless steel rod with a continuous right-hand metric thread.',
             application='Set the spacing of plates with opposing nuts or trim the rod to fit a fixture.',
             principle='Length sets the end-to-end distance. Both ends accept the same coarse thread.',
             keywords=['all thread', 'stud', 'шпилька', 'різьбова шпилька', 'різьбовий стрижень'])
    generate('threaded-rods', 'double-ended-stud', 'Double-ended stud', stud,
             [dict(Nominal=d, Length=l, FirstThread=a, SecondThread=b, ShankDiameter=s)
              for d, l, a, b, s in [(6, 30, 7, 12, 5.3), (4, 20, 5, 8, 3.5),
                                    (5, 25, 6, 10, 4.4), (8, 40, 10, 16, 7)]],
             options=size, specs={'Shank diameter': 'ShankDiameter'},
             seat={'Mounting thread': 'FirstThread', 'Nut thread': 'SecondThread',
                   'Plain grip': lambda d: mm(d['Length'] - d['FirstThread'] - d['SecondThread'])},
             description='Two metric threaded ends separated by a reduced plain shank.',
             application='Leave the short end in a tapped base while removing the nut and cover.',
             principle='Set FirstThread and SecondThread independently. Keep their sum below Length to preserve the grip.',
             keywords=['stud bolt', 'double end stud', 'шпилька', 'двостороння шпилька', 'двобічна шпилька'])
    generate('nuts', 'coupling-nut', 'Hex coupling nut', coupling,
             [dict(Nominal=d, Width=w, Height=d*3) for d, w in [(6, 10), (8, 13), (10, 17), (12, 19)]],
             standard='DIN 6334', family='nut', options={'Thread': designation},
             specs={'Across flats': 'Width', 'Height': 'Height'},
             seat={'Depth to center': lambda d: mm(d['Height']/2)},
             description='A long hexagonal nut with a continuous metric thread and six wrench flats.',
             application='Join two threaded rods or extend a stud in a jig. Allow space for a wrench.',
             principle='The two ends share an open bore. Adjust Height to change the available engagement.',
             keywords=['connector nut', 'extension nut', 'long nut', 'подовжена гайка', 'зʼєднувальна гайка'])
    generate('nuts', 't-slot-nut', 'T-slot nut', slot,
             [dict(Nominal=d, Width=w, Height=h, BaseHeight=b, NeckWidth=n) for d, w, h, b, n in
              [(6, 13, 10, 6, 7.7), (5, 10, 8, 4, 5.7), (8, 15, 12, 6, 9.7), (10, 18, 14, 7, 11.7)]],
             standard='DIN 508', family='nut',
             options={'Thread': designation, 'Slot width': lambda d: mm(d['NeckWidth'] + .3)},
             specs={'Height': 'Height', 'Foot width': 'Width'},
             seat={'Neck width': 'NeckWidth', 'Foot thickness': 'BaseHeight'},
             description='A square-foot nut with a raised sliding neck for machine table T-slots.',
             application='Locate clamps and adjustable stops along a slotted fixture table.',
             principle='The neck follows the slot opening. The wider foot bears against the underside of the lips.',
             keywords=['T-nut', 'fixture table', 'Т-подібна гайка', 'пазова гайка', 'сухар', 'Т-паз'])
    generate('spacers', 'male-female-standoff', 'Male-female hex standoff', standoff,
             [dict(Nominal=d, Length=l, Width=w, StudLength=s, TapDepth=t) for d, l, w, s, t in
              [(3, 12, 5.5, 6, 6), (3, 6, 5.5, 5, 4), (3, 20, 5.5, 6, 8),
               (4, 12, 7, 6, 8), (4, 20, 7, 8, 10)]],
             options=size, specs={'Material': 'Brass', 'Across flats': 'Width'},
             seat={'Stud length': 'StudLength', 'Blind thread depth': 'TapDepth'},
             description='A brass board support with a projecting stud and a blind tapped socket.',
             application='Stack circuit boards above a threaded chassis or another support.',
             principle='Length is the gap between seating faces. Keep TapDepth below Length to leave a socket floor.',
             keywords=['PCB spacer', 'pillar', 'male female', 'стійка для плат', 'латунна стійка', 'дистанційна стійка'])
    generate('inserts', 'heat-set-insert', 'Brass heat-set insert', heat,
             [dict(Nominal=d, Length=l, Outside=o, PilotDiameter=b, Lead=a) for d, l, o, b, a in
              [(3, 5.7, 4.6, 4, 1), (3, 4, 4.6, 4, .7), (4, 6, 6.3, 5.5, 1),
               (5, 8, 7.1, 6.2, 1.5), (6, 10, 9, 7.8, 2)]],
             options=size, specs={'Material': 'Brass', 'Outside diameter': 'Outside'},
             seat={'Lead diameter': 'PilotDiameter', 'Lead length': 'Lead'},
             description='A brass insert with two fluted bands and a reduced pilot for thermoplastic bosses.',
             application='Add a serviceable thread to a printed housing. Test the bore on a sample of the same print.',
             principle='The lead centers the insert and the waist retains plastic. Straight flutes approximate the knurl. '
                       'PilotDiameter describes the insert itself. Choose the hole size for the actual insert and material.',
             keywords=['heat set insert', '3D printing', 'printed parts', 'термовставка', 'термовтулка',
                       'латунна вставка', 'різьбова вставка', 'вплавна гайка', 'для 3д друку'])
    generate('inserts', 'press-in-insert', 'Barbed press-in insert', press,
             [dict(Nominal=d, Length=l, Outside=o, RootDiameter=b) for d, l, o, b in
              [(3, 6, 4.8, 4.2), (4, 7, 6.4, 5.6), (5, 8, 7.5, 6.6), (6, 10, 9, 7.9)]],
             options=size, specs={'Material': 'Brass', 'Rib diameter': 'Outside'},
             seat={'Root diameter': 'RootDiameter'},
             description='A hollow brass insert with four angled ribs for a molded or printed boss.',
             application='Place a reusable screw thread in a housing. Verify interference and wall thickness on a trial part.',
             principle='The tapered faces lead into the bore. The rear shoulders resist withdrawal. '
                       'RootDiameter and Outside describe the rib profile.',
             keywords=['push in insert', 'ribbed bushing', 'втулка', 'латунна вставка', 'запресовувана вставка'])
    generate('inserts', 'flanged-threaded-insert', 'Flanged threaded insert', flanged,
             [dict(Nominal=d, Length=l, External=e, FlangeDiameter=f, FlangeHeight=h) for d, l, e, f, h in
              [(4, 8, 8, 11, 2), (3, 6, 6, 9, 1.6), (5, 10, 10, 14, 2.5), (6, 12, 12, 16, 3)]],
             options={'Thread': designation, 'External thread': lambda d: f"M{d['External']}", 'Length': 'Length'},
             specs={'External pitch': lambda d: mm(SIZES[d['External']][0])},
             seat={'Flange diameter': 'FlangeDiameter', 'Flange height': 'FlangeHeight'},
             description='A threaded steel adapter with a smaller tapped bore and a slotted flange.',
             application='Adapt a tapped housing to a smaller fastener. Allow clearance for the flange.',
             principle='The flange seats against the housing face. Length excludes the flange. '
                       'The outer and inner threads follow External and Nominal respectively.',
             keywords=['reducer bushing', 'screw in insert', 'перехідна втулка', 'різьбовий перехідник', 'фланцева вставка'])
    generate('inserts', 'helical-thread-insert', 'Helical thread insert', helical,
             [dict(Nominal=d, Length=1.5*d, Pitch=SIZES[d][0]) for d in [4, 3, 5, 6, 8]],
             options=size, specs={'Material': 'Stainless steel'},
             seat={'Outside envelope': lambda d: mm(d['Nominal'] + 1.6*d['Pitch'])},
             description='A tangless wire coil with a diamond-shaped section in the installed position.',
             application='Check engagement depth and space around a reinforced female thread in a soft metal housing.',
             principle='Pitch controls the spacing and wire section. The installed profile is approximate. '
                       'Use the specified insert tap and drill sizes for the chosen part.',
             keywords=['wire thread insert', 'repair coil', 'різьбова вставка', 'спіральна вставка', 'відновлення різьби'])
    generate('screws', 'thumb-screw', 'Fluted thumb screw', thumb,
             [dict(Length=l, FullThread=1, ThreadLength=l/2, Nominal=d, HeadHeight=h, HeadDiameter=o)
              for d, l, h, o in [(4, 16, 6, 15), (3, 10, 5, 12), (5, 20, 7, 18), (6, 25, 8, 22)]],
             options=size, specs={'Head diameter': 'HeadDiameter', 'Head height': 'HeadHeight'},
             units={'FullThread': ''}, family='thumb-screw', head='Thumb',
             seat={'Clearance hole': lambda d: mm(SIZES[d['Nominal']][2])},
             description='A hand-operated screw with a broad, straight-fluted head.',
             application='Fasten a service panel or set the position of an adjustable stop without a driver.',
             principle='Measure Length from the underside of the head. Use FullThread = 0 to set ThreadLength from the tip.',
             keywords=['hand screw', 'thumbscrew', 'knurled', 'накатка', 'гвинт з накаткою', 'ручний гвинт'])


if __name__ == '__main__':
    main()

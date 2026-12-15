"""Generate equipment feet and unloaded cylindrical mounts with SolidCraft."""
import sys
from math import isclose

from component import build
from configure_pairs import read
from hardware import mm
from iso_nuts import SIZES
from motion import ROOT, STEEL, Part, run
from special_bearings import polymer
from threaded_parts import designation, pitch, thread

GROUP = 'enclosures/feet'
SIZE = {'Diameter': 'Diameter', 'Height': 'Height'}
RUBBER = '#434a54'


def adhesive(d):
    # The adhesive is included in the installed height. The peel liner is omitted.
    p = Part(**d)
    p.cylinder('Moulded pad', 'Diameter', 'Height - Adhesive', 'Adhesive', body_name='Polyurethane pad')
    p.add('solid.fillet', name='Rounded contact edge', edges=[[0, d['Diameter']/2, d['Height']]],
          radius='(Height - Adhesive) / 4')
    polymer(p, ['Polyurethane pad'], 'Polyurethane', '#59626b', 1.2)
    p.cylinder('Adhesive film', 'Diameter', 'Adhesive', body_name='Bond layer')
    polymer(p, ['Bond layer'], 'Acrylic adhesive', '#d4bd8d', 1.04)
    return p


def foot(d):
    p = Part(**d, SeatHeight='Height - Depth - Washer')
    p.cylinder('Rubber blank', 'Diameter', 'Height', body_name='Rubber foot')
    p.add('solid.fillet', name='Rounded rim', edges=[[0, d['Diameter']/2, d['Height']]],
          radius='min(Height / 7, (Diameter - Recess) / 6)')
    p.bore('Height', 'Hole')
    p.cylinder('Head and washer pocket', 'Recess', 'Depth + Washer + 1 mm', 'SeatHeight', 'cut')
    polymer(p, ['Rubber foot'], 'Rubber', RUBBER, 1.15)
    p.cylinder('Load spreader', 'Recess', 'Washer', 'SeatHeight', body_name='Washer')
    p.bore('Height', 'Hole', targets=['Washer'])
    p.finish('Washer', STEEL)
    return p


def mount(d):
    socket = 'TapDepth' in d
    p = Part(**d, Rim='Plate / 2', Disc='Diameter - 2.2 * Rim')
    p.cylinder('Elastic core', 'Diameter', 'Height - 2 * Plate', 'Plate', body_name='Rubber core')
    p.add('solid.fillet', name='Moulded ends', radius='Rim',
          edges=[[0, d['Diameter']/2, z] for z in (d['Plate'], d['Height']-d['Plate'])])
    if socket:
        p.add('parameters.add', name='Boss', expression='Nominal * 1.5')
        p.add('parameters.add', name='BossStart', expression='Height - TapDepth - Plate/2')
        p.cylinder('Seat for threaded insert', 'Boss', 'TapDepth', 'BossStart', 'cut')
    polymer(p, ['Rubber core'], 'Rubber', RUBBER, 1.15)

    p.cylinder('Lower end plate', 'Disc', 'Plate', body_name='Lower stud')
    p.cylinder('Lower shank', 'Nominal', 'StudLength', '-StudLength', 'join', targets=['Lower stud'])
    thread(p, d['Nominal'], -d['StudLength']/2, 'Lower thread')
    p.finish('Lower stud', STEEL)

    body = 'Threaded socket' if socket else 'Upper stud'
    p.cylinder('Upper end plate', 'Disc', 'Plate', 'Height - Plate', body_name=body)
    if socket:
        p.cylinder('Insert boss', 'Boss', 'TapDepth - Plate/2', 'BossStart', 'join', targets=[body])
        p.cylinder('Blind tap', 'Nominal', 'TapDepth + 1 mm', 'Height - TapDepth', 'cut', targets=[body])
        thread(p, d['Nominal'], d['Height'] - d['TapDepth']/2, 'Socket thread')
    else:
        p.cylinder('Upper shank', 'Nominal', 'StudLength', 'Height', 'join', targets=[body])
        thread(p, d['Nominal'], d['Height'] + d['StudLength']/2, 'Upper thread')
    p.finish(body, STEEL)
    return p


def verify(folder, keys, count):
    for path in folder.rglob('*.sc'):
        d = {p['name']: float(p['expr'].split()[0]) for p in read(path)['params'] if p['name'] in keys}
        checks = Part()
        edits = {'Height': .8, 'Diameter': .5}
        if 'StudLength' in d:
            edits['StudLength'] = .5
        for edited in (False, True):
            if edited:
                checks.add('parameters.change', changes={k: mm(d[k]+a) for k, a in edits.items()})
            checks.add('inspect.measure')
            checks.add('inspect.interference')
            checks.add('model.threads')
        first, _, threads, change, other, _, new_threads = run(checks.steps, '--in', path)
        assert not change['errors'], (path, change)
        for report, info in ((first, threads), (other, new_threads)):
            if report is other:
                d.update({k: d[k]+a for k, a in edits.items()})
            bodies = report['bodies']
            assert len(bodies) == count and not report.get('unmeasured_bodies'), path
            assert all(b['closed'] and b['volume_mm3'] > 0 and b['kernel']['shells'] == 1
                       for b in bodies), path
            r = d['Diameter']/2
            stud = d.get('StudLength', 0)
            for key, limit, x, z in [('min', min, -r, -stud),
                                     ('max', max, r, d['Height'] + (0 if 'TapDepth' in d else stud))]:
                for axis, target in enumerate((x, x, z)):
                    bound = limit(b['bbox'][key][axis] for b in bodies)
                    assert isclose(bound, target, abs_tol=.001), (path, bound, target)
            if stud:
                expected = [(False, stud), ('TapDepth' in d, d.get('TapDepth', stud))]
                for t, (inside, length) in zip(info['threads'], expected, strict=True):
                    assert t['internal'] == inside and t['designation'] == designation(d), (path, t)
                    assert t['hand'] == 'right' and isclose(t['pitch'], SIZES[d['Nominal']][0]), path
                    assert isclose(t['end'] - t['start'], length, abs_tol=.001), (path, t)


def generate(slug, title, make, rows, bodies=2, **fields):
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    build(GROUP, slug, title, make, rows, bodies=bodies, **fields)
    verify(ROOT.parent / GROUP / slug, rows[0], bodies)


def isolator(socket):
    rows = []
    # Thread, body diameter, unloaded height between mounting faces, stud projection, plate.
    for n, d, h, length, plate in [
        (6, 20, 20, 20, 2), (4, 10, 10, 10, 1.2), (4, 15, 15, 10, 1.4),
        (5, 15, 15, 12, 1.4), (5, 20, 20, 15, 2), (6, 20, 15, 20, 2),
        (8, 30, 20, 20, 2), (8, 30, 30, 20, 2), (10, 50, 30, 25, 2), (10, 50, 50, 25, 2),
    ]:
        dims = dict(Nominal=n, Diameter=d, Height=h, StudLength=length, Plate=plate)
        if socket:
            dims['TapDepth'] = n
        rows.append(dims)
    seat = {'Stud projection': 'StudLength', 'End plate thickness': 'Plate',
            'Overall length': lambda d: mm(d['Height'] + d['StudLength'] * (1 if socket else 2))}
    if socket:
        seat['Socket depth'] = 'TapDepth'
    generate('socket-vibration-mount' if socket else 'stud-vibration-mount',
             'Stud and socket vibration mount' if socket else 'Double-stud vibration mount',
             mount, rows, bodies=3, standard='Type B' if socket else 'Type A',
             options={'Thread': designation, **SIZE}, seat=seat,
             specs={'Pitch': pitch, 'Material': 'Rubber / steel'},
             description='Cylindrical rubber isolator bonded to steel end plates with ' +
                         ('a lower stud and an upper blind socket.' if socket else 'two threaded studs.'),
             application='Check motor and frame spacing before designing a mounting bracket.',
             principle='Height spans the two mounting faces without compression. StudLength measures the '
                       'projection from each male face. ' +
                       ('Check the screw projection against TapDepth before assembly. ' if socket else '') +
                       'Confirm the exact end fittings for the selected mount. This layout omits load and deflection.',
             notes={'Plate': 'Thickness of each bonded steel disc.', 'Height': 'Unloaded height including both discs.',
                    'StudLength': 'Threaded length outside the end plate.'},
             keywords=['anti vibration', 'rubber bobbin', 'silent block', 'damper', 'vibration isolator',
                       'віброізолятор', 'віброопора', 'демпфер', 'віброгасник', 'гумова опора',
                       'male female' if socket else 'male male', 'шпилька гайка' if socket else 'дві шпильки'])


if __name__ == '__main__':
    generate('rubber-foot', 'Recessed rubber foot', foot, [
        dict(Diameter=d, Height=h, Hole=a, Recess=b, Depth=c, Washer=w)
        for d, h, a, b, c, w in [(24, 11, 6, 12, 6, 1), (12.7, 6.35, 3.1, 6.35, 4, .5),
                                  (19, 7.2, 4.8, 9.6, 3.2, .8), (19, 9.5, 3.17, 9.5, 4, .5),
                                  (26.5, 13, 4.7, 9.5, 5, .8), (37, 15, 6, 12, 8, 1)]],
             options=SIZE, specs={'Material': 'Rubber / steel'},
             seat={'Through hole': 'Hole', 'Recess diameter': 'Recess', 'Recess depth': 'Depth',
                   'Washer thickness': 'Washer'},
             description='Round rubber foot with a recessed steel washer and a through hole.',
             application='Mount a printer, small machine or instrument case with a screw from the contact side.',
             principle='The flat mounting face is at Z = 0. Hole clears the shank. Keep the screw head '
                       'smaller than Recess and shorter than Depth so it stays inside the foot.',
             notes={'Depth': 'From the contact surface to the washer.', 'Recess': 'Diameter of the head pocket.'},
             keywords=['screw-on feet', 'rubber bumper', 'гумова ніжка', 'гумові ніжки', 'ніжка під гвинт'])
    generate('adhesive-foot', 'Self-adhesive foot', adhesive, [
        dict(Diameter=d, Height=h, Adhesive=.15) for d, h in [(12.7, 3.5), (8, 2.8), (19.1, 4.1)]],
             options=SIZE, specs={'Material': 'Polyurethane'}, seat={'Adhesive thickness': 'Adhesive'},
             description='Flat round polyurethane pad with a pressure-sensitive backing layer.',
             application='Space an instrument enclosure above a desk or cushion the travel of a small lid.',
             principle='Place the adhesive face at Z = 0 against the enclosure. Height includes the bond layer. '
                       'Changing Adhesive keeps the overall installed height fixed.',
             keywords=['stick-on feet', 'bumper pad', 'самоклейна ніжка', 'самоклейні ніжки', 'відбійник'])
    isolator(False)
    isolator(True)

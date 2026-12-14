"""Build ISO 7379 shoulder screws with editable journals and reduced threaded ends."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from hardware import build, command, evaluate, hexagon, mm
from motion import run
from screws import ROOT

DIRECTORY = ROOT / 'shoulder-screw'
BODY = 'Hex socket shoulder screw'
# Thread d, pitch P, shoulder ds, projection b, head dk and k, socket s and t,
# thread relief diameter dg2, radii r1 and r2, selected shoulder lengths l (mm).
# Use the nominal ISO shoulders, including 6.5, 13 and 25 mm.
SIZES = {
    6:  (1,     8, 11, 13, 5.5, 4, 3.3,  4.49, .4, .53, (20, 12, 16, 25)),
    5:  (.8,  6.5, 9.5, 10, 4.5, 3, 2.4, 3.77, .25, .5, (10, 12, 16, 20)),
    8:  (1.25, 10, 13, 16, 7,   5, 4.2,  6.14, .6, .64, (16, 20, 25, 30)),
    10: (1.5,  13, 16, 18, 9,   6, 4.9,  7.80, .6, .77, (20, 30, 40)),
    12: (1.75, 16, 18, 24, 11,  8, 6.6,  9.46, .6, .87, (25, 40, 50)),
    16: (2,    20, 22, 30, 14, 10, 8.8, 13.15, .8, 1.14, (30, 50, 60)),
    20: (2.5,  25, 27, 36, 16, 12, 10,  16.44, .8, 1.38, (40, 60, 80)),
}
VARIANTS = [(d, length) for d, data in SIZES.items() for length in data[-1]]
COMMENTS = {
    'ShoulderLength': 'Under the head to the shoulder stop face. Keep longer than the head relief.',
    'ShoulderDiameter': 'Smooth bearing diameter. Leave room for the reduced thread and its fillet.',
    'ThreadLength': 'Total projection from the shoulder stop to the tip, including the thread relief.',
    'Nominal': 'Coarse thread major diameter. Change size through Config Table.',
    'HeadDiameter': 'Outside diameter of the plain cylindrical head.',
    'HeadHeight': 'Height above the bearing face.',
    'KeySize': 'Nominal hex key width across flats.',
    'KeyDepth': 'Depth of the hex socket from the top face.',
    'ReliefDiameter': 'Root diameter of the recess between the bearing shoulder and the thread.',
    'ReliefLength': 'Unthreaded runout included in ThreadLength. Keep shorter than ThreadLength.',
    'HeadRadius': 'Root radius under the head.',
    'StopRadius': 'Root radius at the shoulder stop face.',
}


def dimensions(d, length):
    pitch, ds, b, dk, k, key, depth, relief, r1, r2, _ = SIZES[d]
    return dict(ShoulderLength=length, ShoulderDiameter=ds, ThreadLength=b, Nominal=d,
                HeadDiameter=dk, HeadHeight=k, KeySize=key, KeyDepth=depth,
                ReliefDiameter=relief, ReliefLength=2*pitch, HeadRadius=r1, StopRadius=r2)


def label(d, length):
    return f"Ø{SIZES[d][1]:g} × {length} mm · M{d}"


def design():
    dims = dimensions(*VARIANTS[0])
    steps = [command('parameters.add', name=k, expression=mm(v), comment=COMMENTS[k],
                     favorite=k in ('ShoulderLength', 'ShoulderDiameter', 'ThreadLength'))
             for k, v in dims.items()]
    # The under-head plane is Z=0. The stop face is always at -ShoulderLength.
    steps += [
        command('parameters.add', name='UnderHeadLength', expression='ShoulderLength + ThreadLength',
                comment='Distance from the underside of the head to the screw tip.'),
        command('parameters.add', name='ThreadExtent', expression='ThreadLength - ReliefLength',
                comment='Threaded land from the tip to the relief. Edit ThreadLength.'),
        command('solid.cylinder', name='Plain head', diameter='HeadDiameter', height='HeadHeight',
                body_name=BODY),
        command('solid.chamfer', name='Head rim', edges=[[6.5, 0, 5.5]], distance='HeadDiameter * 0.04'),
        command('solid.cylinder', name='Head relief', operation='join', base=[0, 0, '-2 mm'],
                diameter='ShoulderDiameter - 0.4 mm', height='2 mm'),
        command('solid.fillet', name='Head root', edges=[[3.8, 0, 0]], radius='HeadRadius'),
        command('solid.cylinder', name='Smooth shoulder', operation='join',
                base=[0, 0, '-ShoulderLength'], diameter='ShoulderDiameter', height='ShoulderLength - 2 mm'),
        command('solid.chamfer', name='Shoulder lead', edges=[[4, 0, -20]], distance='0.2 mm'),
        command('solid.cylinder', name='Thread relief', operation='join', diameter='ReliefDiameter',
                base=[0, 0, '-ShoulderLength - ReliefLength'], height='ReliefLength'),
        command('solid.fillet', name='Shoulder root', edges=[[4.49/2, 0, -20]], radius='StopRadius'),
        command('solid.cylinder', name='Thread blank', operation='join', diameter='Nominal',
                base=[0, 0, '-UnderHeadLength'], height='ThreadExtent'),
        *hexagon('Drive profile', 'KeySize', 'HeadHeight'),
        command('solid.extrude', name='Hex socket', operation='cut', distance='-KeyDepth'),
        command('solid.cone', name='Socket entry', operation='cut', base=[0, 0, 'HeadHeight'],
                radius='KeySize * 0.59', top_radius='KeySize * 0.49', height='-KeySize * 0.10'),
        # The thread designation follows the actual face diameter when changing rows.
        command('solid.thread', name='Reduced metric thread', face=[3, 0, -28], modeled=True,
                length='ThreadExtent', tip='start', ease_out='short'),
        command('material.assign', bodies=[BODY], material='Steel'),
        command('config.configure', params=list(dims)),
        command('config.row', name='Default', rename=label(*VARIANTS[0])),
    ]
    for size in VARIANTS[1:]:
        steps.append(command('config.row', name=label(*size),
                             values={k: mm(v) for k, v in dimensions(*size).items()}))
    return dict(commands=steps)


def save_size(base, path, size):
    with ZipFile(base) as archive:
        doc = json.loads(archive.read('document.json'))
        container = archive.read('container.json')
    table = doc['configs']
    table['active'] = label(*size)
    row = next(r for r in table['rows'] if r['name'] == table['active'])
    doc['name'] = 'ISO 7379 ' + row['name']
    table['row_identities'] = {str(r['id']): int.from_bytes(
        sha256(('ISO 7379/' + r['name']).encode()).digest()[:6], 'big') for r in table['rows']}
    params = {p['name']: p for p in doc['params']}
    for column, cell in zip(table['columns'], row['cells'], strict=True):
        params[column['param']]['expr'] = cell
    with ZipFile(path, 'w') as archive:
        archive.writestr(ZipInfo('document.json'), json.dumps(doc, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=False).encode(), compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo('container.json'), container, compress_type=ZIP_DEFLATED)


def check_geometry(measure, threads, dims):
    body, = measure['bodies']
    assert body['closed'] and body['volume_mm3'] > 0
    r = dims['HeadDiameter']/2
    tip = -dims['ShoulderLength'] - dims['ThreadLength']
    expected = [-r, -r, tip, r, r, dims['HeadHeight']]
    actual = body['bbox']['min'] + body['bbox']['max']
    assert all(abs(x-y) < .001 for x, y in zip(actual, expected)), (actual, expected)
    thread, = threads['threads']
    assert not thread['internal'] and thread['designation'] == f"M{dims['Nominal']}"
    assert thread['pitch'] == SIZES[dims['Nominal']][0]
    extent = dims['ThreadLength'] - dims['ReliefLength']
    assert abs(thread['end'] - thread['start'] - extent) < .001, thread


def verify(path, size):
    steps = [command('config.table'), command('inspect.measure'), command('model.threads')]
    if size == VARIANTS[0]:
        for target in (VARIANTS[-1], (5, 10)):
            steps += [command('config.activate', row=label(*target), refuse_failures=True),
                      command('inspect.measure'), command('model.threads')]
        steps += [command('parameters.change', changes=dict(ShoulderLength='15.5 mm',
                          ShoulderDiameter='6.4 mm', ThreadLength='11 mm')),
                  command('inspect.measure'), command('model.threads')]
    table, measure, threads, *changes = run(steps, '--in', path)
    assert table['matches'] and table['active'] == label(*size) and len(table['rows']) == len(VARIANTS)
    check_geometry(measure, threads, dimensions(*size))
    if changes:
        for target in (VARIANTS[-1], (5, 10)):
            assert changes.pop(0)['matches']
            check_geometry(changes.pop(0), changes.pop(0), dimensions(*target))
        edit, resized, next_thread = changes
        assert not edit['errors']
        dims = dimensions(5, 15.5)
        dims.update(ShoulderDiameter=6.4, ThreadLength=11)
        check_geometry(resized, next_thread, dims)


def record(d, length):
    pitch, ds, b, dk, k, key, depth, *_ = SIZES[d]
    return dict(id=f'm{d}-{length}', options={'Thread': f'M{d}', 'Shoulder length': mm(length)},
                specs={'Shoulder diameter': mm(ds), 'Threaded end': mm(b), 'Pitch': mm(pitch),
                       'Head diameter': mm(dk), 'Head height': mm(k), 'Hex key': mm(key),
                       'Socket depth': mm(depth), 'Material': 'Steel'},
                seat={'Nominal journal': mm(ds), 'Stop face below head': mm(length),
                      'Mating thread': f'M{d} × {pitch:g}', 'Under-head length': mm(length + b)})


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        base = build(folder, 'ISO 7379', design())
        report = evaluate(base)
        assert not any(f.get('error') or f.get('warning') for f in report['timeline'])
        assert all(s['status'] == 'solved' and not s['dof'] for s in report['sketches'])
        outputs = {}
        for i, size in enumerate(VARIANTS):
            key = record(*size)['id']
            source = folder / (key + '.sc')
            save_size(base, source, size)
            verify(source, size)
            outputs['model.sc' if not i else 'variants/' + key + '.sc'] = source.read_bytes()
        (DIRECTORY / 'variants').mkdir(parents=True, exist_ok=True)
        for name, data in outputs.items():
            (DIRECTORY / name).write_bytes(data)
        item = DIRECTORY / 'item.yml'
        header = item.read_text().split('variants:')[0]
        item.write_text(header + 'variants:\n' + ''.join(
            '  - ' + json.dumps(record(*size), ensure_ascii=False) + '\n' for size in VARIANTS))
        print(f'Checked {len(VARIANTS)} shoulder screws, size changes and independent journal and thread edits.')


if __name__ == '__main__':
    main()

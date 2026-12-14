"""Build and verify the ISO 4026 to 4029 socket set screws."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from motion import run
from screws import CLI, Script, THREADS, mm
from thread_controls import install, settings

ROOT = Path(__file__).resolve().parents[2] / 'catalog/fastening/set-screws'
FLAT, CONE, DOG, CUP = ('flat-point-set-screw', 'cone-point-set-screw',
                        'dog-point-set-screw', 'cup-point-set-screw')
DEFAULT = (6, 12)
LABELS = {
    FLAT: ('ISO 4026', 'Flat point set screw', 'Flat', 'DIN 913'),
    CONE: ('ISO 4027', 'Cone point set screw', 'Cone', 'DIN 914'),
    DOG: ('ISO 4028', 'Dog point set screw', 'Dog', 'DIN 915'),
    CUP: ('ISO 4029', 'Cup point set screw', 'Cup', 'DIN 916'),
}
# Hex key, socket depth, flat/dog diameter, truncated cone diameter, cup diameter.
# Each size uses the long dog. The cup on the short M3 x 4 has a shallower socket.
SIZES = {
    3: (1.5, 2, 2, .75, 1.4),
    4: (2, 2.5, 2.5, 1, 2),
    5: (2.5, 3, 3.5, 1.25, 2.5),
    6: (3, 3.5, 4, 1.5, 3),
    8: (4, 5, 5.5, 2, 5),
    10: (5, 6, 7, 2.5, 6),
}
LENGTHS = {
    3: (4, 6, 8, 12), 4: (6, 8, 10, 12), 5: (6, 8, 10, 12),
    6: (8, 10, 12, 16), 8: (10, 12, 16, 20), 10: (12, 16, 20, 25),
}
ROWS = [DEFAULT] + [(d, l) for d in LENGTHS for l in LENGTHS[d] if (d, l) != DEFAULT]
SHANK = 'Length - PointLength - SocketChamfer'
COMMENTS = {
    'Nominal': 'Pick the matching metric diameter in Config Table to update the point and socket too.',
    'Length': 'Overall distance from the contact end to the socket face, including the point.',
    'PointDiameter': 'Diameter of the contact flat, cylindrical dog or circular cup rim.',
    'DogLength': 'Axial length of the locating pin up to the shoulder bevel.',
    'SocketWidth': 'Distance between the parallel internal hex flats.',
    'SocketDepth': 'Depth of the socket below the drive face.',
    'SocketChamfer': 'Outer 45 degree edge break at the drive face.',
}
DESCRIPTIONS = {
    FLAT: (
        'A headless socket screw with a flat circular contact face and a beveled edge.',
        'Use the flat end against a shaft flat or a pressure pad in an adjustable joint.',
        'The end face spreads the contact force over a circular area. Align the face with the mating flat.',
        ['flat tip', 'плоский торець', 'з плоским кінцем', 'плоский кінець']),
    CONE: (
        'A headless screw with a 90° truncated cone and a small flat at the tip.',
        'Use the cone to locate a knob or collar in a matching dimple on the shaft.',
        'The taper guides the point into the recess. Changing PointDiameter changes the flat and cone length together.',
        ['conical', 'truncated cone', 'конічний', 'з конічним кінцем', 'конусний', 'зрізаний конус']),
    DOG: (
        'A socket set screw with a reduced cylindrical point below a tapered shoulder.',
        'Use the dog point in a matching hole or groove when the shaft and hub need positive location.',
        'The cylindrical point engages the recess. Check its diameter, depth and running clearance independently of the thread.',
        ['full dog', 'spigot', 'pin point', 'цапфа', 'з циліндричним кінцем', 'циліндричний виступ']),
    CUP: (
        'A headless socket screw with a recessed conical cup and a circular contact edge.',
        'Use on a pulley or shaft collar where a small circular indentation on the shaft is acceptable.',
        'The 120° recess leaves a contact rim. PointDiameter sets the outside diameter of that rim.',
        ['hollow point', 'cup tip', 'чашковий', 'лунка', 'з лункою', 'увігнутий', 'з чашковим кінцем']),
}


def dimensions(style, d, length):
    key, depth, flat, cone, cup = SIZES[d]
    if style == CUP and (d, length) == (3, 4):
        depth = 1.2
    point = cone if style == CONE else cup if style == CUP else flat
    return dict(Nominal=d, Length=length, PointDiameter=point,
                **({'DogLength': d/2} if style == DOG else {}),
                SocketWidth=key + .04, SocketDepth=depth, SocketChamfer=.6*THREADS[d][0])


def span(dims):
    return dims['Length'] - dims.get('DogLength', 0) - (dims['Nominal'] - dims['PointDiameter'])/2 - dims['SocketChamfer']


def preset(style, d, length):
    dims = dimensions(style, d, length)
    values = {name: mm(v) for name, v in dims.items()}
    # Reserve a shorter length for FullThread = 0 even on the shortest dog points.
    values.update(settings(length))
    values['ThreadLength'] = mm(round(min(length/2, .75*span(dims)), 2))
    return values


def design(style):
    script = Script()
    add, param = script.add, script.parameter
    for name, value in dimensions(style, *DEFAULT).items():
        param(name, value, COMMENTS[name])
    param('PointLength', ('DogLength + ' if style == DOG else '') + '(Nominal - PointDiameter) / 2',
          'Distance from contact end to start of the straight thread.')
    param('ThreadLength', SHANK, 'Threaded part of the straight shank.')
    body = LABELS[style][1]
    add('solid.cylinder', name='Straight shank', body_name=body, diameter='Nominal',
        base=[0, 0, 'PointLength'], height=SHANK)
    add('solid.cone', name='Drive end bevel', base=[0, 0, 'Length - SocketChamfer'],
        diameter='Nominal', top_diameter='Nominal - 2 * SocketChamfer', height='SocketChamfer', operation='join')
    add('solid.cone', name='Point taper', diameter='PointDiameter', top_diameter='Nominal',
        base=[0, 0, 'DogLength' if style == DOG else 0],
        height='PointLength - DogLength' if style == DOG else 'PointLength', operation='join')
    if style == DOG:
        add('solid.cylinder', name='Locating dog', diameter='PointDiameter', height='DogLength', operation='join')
    if style == CUP:
        add('solid.cone', name='120 degree cup', diameter='PointDiameter', top_diameter=0,
            height='PointDiameter / (2 * sqrt(3))', operation='cut')

    add('sketch.create', name='Socket profile', plane='XY', offset='Length')
    add('sketch.line', closed=True, points=[
        [f'SocketWidth * ({x}) / (2 * sqrt(3))', f'SocketWidth * ({y}) / 2']
        for x, y in [(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)]])
    add('sketch.solve')
    add('sketch.finish')
    add('solid.extrude', name='Hex socket', distance='-SocketDepth', operation='cut')
    add('solid.cone', name='Socket entry', operation='cut', base=[0, 0, 'Length'],
        radius='SocketWidth * 0.59', top_radius='SocketWidth * 0.49', height='-SocketWidth * 0.1')
    # A fixed start at the point end keeps the partial thread on that side
    # when another size is activated. The thread service derives the pitch.
    add('solid.thread', name='Right hand metric thread', face=[3, 0, 5], **{'from': [0, 0, 0]},
        length='ThreadLength', tip='none', modeled=True, ease_out='short')
    add('material.assign', bodies=[body], material='Steel')
    return script


def template(style):
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'model.sc'
        result = subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path],
                                input=design(style).to_json(), capture_output=True, text=True, timeout=120)
        if result.returncode:
            raise ValueError(result.stderr[:800])
        with ZipFile(path) as archive:
            doc = json.loads(archive.read('document.json'))
    rows, keys = [], {}
    for i, (d, length) in enumerate(ROWS, doc['next_id']):
        row = preset(style, d, length)
        label = f'M{d} × {length}'
        rows.append(dict(id=i, name=label, cells=list(row.values())))
        keys[str(i)] = int.from_bytes(sha256(f'{style}/{label}'.encode()).digest()[:6], 'big')
    doc['next_id'] += len(rows)
    doc['configs'] = dict(columns=[dict(param=k) for k in preset(style, *DEFAULT)],
                          rows=rows, row_identities=keys, active=rows[0]['name'])
    doc['favorites'] = ['PointDiameter'] + (['DogLength'] if style == DOG else [])
    install(doc, SHANK)
    params = {p['name']: p for p in doc['params']}
    params['FullThread']['comment'] = '1 = entire straight shank. 0 = use ThreadLength from the point shoulder.'
    params['ThreadLength']['comment'] = 'With FullThread = 0, enter a length in mm from the point shoulder toward the socket.'
    return doc


def path_for(style, d, length):
    return ROOT / style / ('model.sc' if (d, length) == DEFAULT else f'variants/m{d}-{length}.sc')


def generate(style):
    doc = template(style)
    params = {p['name']: p for p in doc['params']}
    name, body, point, alias = LABELS[style]
    description, application, principle, keywords = DESCRIPTIONS[style]
    fields = dict(name=body, standard=name, family='set-screw', source='Purchased', head=point,
                  description=description, application=application, principle=principle,
                  keywords=[alias, 'grub screw', 'Allen', 'hex socket', 'headless',
                            'гвинт установочний', 'установлювальний гвинт', 'стопорний гвинт',
                            'гвинт без головки', 'гвинт під шестигранник', *keywords])
    lines = [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fields.items()] + ['variants:']
    for (d, length), row in zip(ROWS, doc['configs']['rows'], strict=True):
        path = path_for(style, d, length)
        doc['name'] = f"{name} {row['name']}"
        doc['configs']['active'] = row['name']
        for col, value in zip(doc['configs']['columns'], row['cells'], strict=True):
            params[col['param']]['expr'] = value
        path.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(path, 'w') as archive:
            for key, data in [('document.json', doc), ('container.json', {'format': 'solidcraft-container/1'})]:
                raw = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
                archive.writestr(ZipInfo(key), raw, compress_type=ZIP_DEFLATED)
        dims = dimensions(style, d, length)
        specs = {'Pitch': mm(THREADS[d][0]), 'Hex key': mm(SIZES[d][0]),
                 'Socket width': mm(dims['SocketWidth']), 'Socket depth': mm(dims['SocketDepth']),
                 'Point diameter': mm(dims['PointDiameter']), 'Material': 'Steel'}
        if style == DOG:
            specs['Dog length'] = mm(dims['DogLength'])
        if style == CONE:
            specs['Included angle'] = '90°'
        if style == CUP:
            specs['Cup angle'] = '120°'
        lines += [f'  - id: m{d}-{length}', f'    options: {{Thread: M{d}, Length: {mm(length)}}}',
                  f'    specs: {json.dumps(specs, ensure_ascii=False)}']
    (ROOT / style / 'item.yml').write_text('\n'.join(lines)+'\n')


def verify(style):
    script = Script()
    for d, length in ROWS:
        script.add('config.activate', row=f'M{d} × {length}', refuse_failures=True)
        script.add('config.table')
        script.add('model.threads')
        script.add('inspect.measure')
    for changes in (dict(FullThread='0', ThreadLength='4.5 mm'), dict(Length='28 mm'), dict(FullThread='1')):
        script.add('parameters.change', changes=changes)
        script.add('model.threads')
    result = run(script.commands, '--in', path_for(style, *DEFAULT))
    for i, (d, length) in enumerate(ROWS):
        _, table, threads, measure = result[i*4:i*4+4]
        assert table['matches']
        t, = threads['threads']
        assert t['designation'] == f'M{d}' and t['pitch'] == THREADS[d][0] and t['hand'] == 'right'
        assert not t['internal'] and t['axis'][2] > .99
        assert abs(t['end'] - t['start'] - span(dimensions(style, d, length))) < .001, t
        body, = measure['bodies']
        assert body['closed'] and body['volume_mm3'] > 0 and body['face_types'].get('other', 0) > 1
        expected = [-d/2, -d/2, 0, d/2, d/2, length]
        actual = body['bbox']['min'] + body['bbox']['max']
        assert all(abs(a-b) < .01 for a, b in zip(expected, actual)), (d, length, actual)
    for i, expected in enumerate([4.5, 4.5, span(dimensions(style, 10, 28))]):
        change, threads = result[len(ROWS)*4+i*2:len(ROWS)*4+i*2+2]
        assert not change['errors'], change
        t, = threads['threads']
        assert abs(t['end'] - t['start'] - expected) < .001


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('styles', nargs='*')
    args = parser.parse_args()
    styles = args.styles or list(LABELS)
    if not set(styles) <= LABELS.keys():
        parser.error('Choose a set screw folder name')
    if not args.check_only:
        for style in styles:
            generate(style)
            print('Built', style, flush=True)
    for style in styles:
        verify(style)
        print('Verified', style, flush=True)

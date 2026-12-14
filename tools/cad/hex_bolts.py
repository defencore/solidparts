"""Build ISO 4014 bolts and cutters using the common hex head and metric thread."""
import hashlib
import json
import math
import subprocess
import zipfile

from screws import CLI, CUTTER, HEADS, HEX, ROOT, THREADS, check, mm
from thread_controls import settings

BOLT = 'hex-bolt'
DEFAULT = (6, 30)
# Width across flats, height, pitch, medium clearance. Reuse ISO 4017 head dimensions.
SIZES = {d: (*HEADS[HEX][d][:2], *THREADS[d][:2]) for d in HEADS[HEX]}
SIZES.update({12: (18, 7.5, 1.75, 13.5), 14: (21, 8.8, 2, 15.5),
              16: (24, 10, 2, 17.5), 20: (30, 12.5, 2.5, 22)})
LENGTHS = {
    3: (16, 20, 25, 30), 4: (20, 25, 30, 35, 40), 5: (20, 25, 30, 35, 40, 45, 50),
    6: (25, 30, 35, 40, 45, 50, 60), 8: (30, 35, 40, 45, 50, 60, 70, 80),
    10: (35, 40, 45, 50, 60, 70, 80, 90, 100), 12: (40, 50, 60, 70, 80, 90, 100),
    14: (45, 50, 60, 70, 80, 90, 100), 16: (50, 60, 70, 80, 90, 100), 20: (60, 70, 80, 90, 100),
}
PAIRS = [DEFAULT] + [(d, l) for d in LENGTHS for l in LENGTHS[d] if (d, l) != DEFAULT]
FOLDER = ROOT / BOLT


def dimensions(d):
    width, height, pitch, clearance = SIZES[d]
    return ({'Pitch': mm(pitch), 'Head height': mm(height), 'Across flats': mm(width), 'Material': 'Steel'},
            {'Clearance hole': mm(clearance)})


def values(d, length, mode, thread=0):
    width, height, _, clearance = SIZES[d]
    row = {}
    if mode != 'seat':
        # All catalog lengths and local custom lengths are in the <= 125 mm band.
        extent = thread or (2*d + 6)
        row.update(Nominal=mm(d), Length=mm(length),
                   **settings(length, extent if extent < length - .04*d else None),
                   HeadHeight=mm(height), AcrossFlats=mm(width))
    if mode != 'model':
        row.update(Clearance=mm(clearance))
    return row


def write_series(mode, template):
    with zipfile.ZipFile(ROOT / HEX / template) as source:
        files = {n:source.read(n) for n in source.namelist() if not n.startswith('cache/')}
    doc = json.loads(files['document.json'])
    table = doc.get('configs', {})
    params = {p['name']:p for p in doc['params']}
    first = min((row['id'] for row in table.get('rows', [])), default=doc['next_id'])
    pairs = [(d, None) for d in SIZES] if mode == 'seat' else PAIRS
    rows, identities = [], {}
    for idx, (d, length) in enumerate(pairs, first):
        name = f'ISO 4014 M{d}' + (f' × {length}' if length else '')
        row = values(d, length, mode)
        rows.append(dict(id=idx, name=name, cells=list(row.values())))
        key = hashlib.sha256(f'{mode}/{name}'.encode()).digest()[:6]
        identities[str(idx)] = int.from_bytes(key, 'big')
    table.update(columns=[dict(param=k) for k in row], rows=rows, row_identities=identities)
    doc.update(configs=table, next_id=first+len(rows))
    if mode == 'seat':
        doc['favorites'] = ['Clearance', 'ThroughDepth']
    for (d, length), entry in zip(pairs, rows, strict=True):
        table['active'] = entry['name']
        doc['name'] = entry['name'] + dict(model='', kit=' with seat tool', seat=' seat tool')[mode]
        for col, expr in zip(table['columns'], entry['cells'], strict=True):
            params[col['param']]['expr'] = expr
        if mode == 'seat':
            relative = f'seats/m{d}.sc'
        elif mode == 'kit':
            relative = f'kits/m{d}-{length}.sc'
        else:
            relative = 'model.sc' if (d,length) == DEFAULT else f'variants/m{d}-{length}.sc'
        files['document.json'] = json.dumps(doc, sort_keys=True, ensure_ascii=False, separators=(',',':')).encode()
        path = FOLDER / relative
        path.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(path,'w') as target:
            for name, data in files.items():
                target.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)


def verify(report, d, length, mode, through=40):
    bodies = report['bodies']
    assert len(bodies) == (2 if mode == 'kit' else 1)
    assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies)
    assert not any(f.get('error') or f.get('warning') for f in report.get('timeline', []))
    if mode != 'seat':
        bolt, = [b for b in bodies if b['name'] != CUTTER]
        check(HEX, d, length, dict(bodies=[bolt]), head=(*SIZES[d][:2],0,0))
    if mode != 'model':
        cutter, = [b for b in bodies if b['name'] == CUTTER]
        assert math.isclose(cutter['bbox']['max'][0]*2, SIZES[d][3], abs_tol=.001)
        assert math.isclose(-cutter['bbox']['min'][2], length or through, abs_tol=.001)


def metadata():
    header = """name: Partially threaded hex bolt
standard: ISO 4014
source: Purchased
family: screw
head: Hex shank
description: A hex bolt with a smooth shank under the head and a shorter threaded end.
application: Use the smooth section through plates and brackets. Check that the mating nut tightens before it reaches the thread runout.
principle: Length starts under the head. The preset thread length stays fixed as you adjust the grip. Select ISO 4017 for a standard fully threaded hex screw.
keywords: [hexagon, external hex, DIN 931, partial thread, plain shank, grip, болт, шестигранний, шестигранна головка, часткова різьба, неповна різьба, гладкий стрижень]
variants:
"""
    lines = []
    for d, length in PAIRS:
        specs, seat = dimensions(d)
        specs.update({'Thread length': mm(2*d+6), 'Nominal grip': mm(length-2*d-6)})
        key = f'm{d}-{length}'
        v = dict(id=key, options={'Thread': f'M{d}', 'Length': mm(length)}, specs=specs, seat=seat,
                 seatModel=f'seats/m{d}.sc', kitModel=f'kits/{key}.sc')
        lines.append('  - ' + json.dumps(v))
    (FOLDER / 'item.yml').write_text(header+'\n'.join(lines)+'\n')


if __name__ == '__main__':
    for mode, template in [('model','model.sc'), ('kit','kits/m6-20.sc'), ('seat','seats/m6.sc')]:
        write_series(mode, template)
    metadata()
    print('Built', len(PAIRS), 'ISO 4014 sizes, kits and', len(SIZES), 'cutters', flush=True)
    for d, lengths in LENGTHS.items():
        for mode, length, path in [('model', lengths[0], f'variants/m{d}-{lengths[0]}.sc'),
                                   ('kit', lengths[-1], f'kits/m{d}-{lengths[-1]}.sc'),
                                   ('seat', None, f'seats/m{d}.sc')]:
            verify(json.loads(subprocess.check_output([CLI,'eval',FOLDER/path])),d,length,mode)
        print(f'Checked M{d}', flush=True)

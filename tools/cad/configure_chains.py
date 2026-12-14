"""Add native pitch and reduction configurations to chain_drives.py output."""
import hashlib
import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path

from chain_drives import (BORES, FAMILIES, INPUT, ROOT, WRAPS, layout, link_placements,
                          radius, run, verify)


def selector(a, b):
    """Select the 18T or 24T placement. A native edit rule permits only these two ratios."""
    if abs(a - b) < 1e-12:
        return f'{a:.12f}'
    return f'({a:.12f} + ({b-a:.12f}) * (2 * Ratio - 3))'


def poses(teeth, count, duplex):
    distance, driver, driven, pins = layout(teeth, count)
    yield 'Input sprocket:1', 0j, driver, 0
    yield 'Output sprocket:1', complex(distance, 0), driven, 0
    for i, name, row in link_placements(count, duplex):
        delta = pins[(i+1) % count] - pins[i]
        yield name, pins[i], math.atan2(delta.imag, delta.real), row


def placements(doc, count, duplex):
    # occurrence.move retains translations but resolves rotation expressions only once.
    # Root-relative rigid joints retain *both* and follow the selected sprocket.
    snap = dict(type='point', point=[0, 0, 0], x=[1, 0, 0], z=[0, 0, 1])
    joints = []
    by_name = {item['name']: item for item in doc['occurrences']}
    for first, second in zip(poses(18, count, duplex), poses(24, count, duplex), strict=True):
        name, p, a, row = first
        assert second[0] == name and second[3] == row
        _, q, b, _ = second
        item = by_name[name]
        item.pop('expressed_moves', None)
        transform = item['transform']
        origin = transform[3]
        angle = math.atan2(transform[0][1], transform[0][0])
        exprs = dict(angle=f'{selector(math.degrees(a), math.degrees(b))} * 1 deg')
        if name == 'Output sprocket:1':
            exprs['offset_x'] = 'CenterDistance'
        elif name != 'Input sprocket:1':
            exprs['offset_x'] = 'Pitch * ' + selector(p.real, q.real)
            exprs['offset_y'] = 'Pitch * ' + selector(p.imag, q.imag)
        if row:
            exprs['offset'] = row
        joints.append(dict(id=doc['next_id'], kind='rigid', name=f'Locate {name}',
                           a=dict(occurrence=0, snap=snap), b=dict(occurrence=item['id'], snap=snap),
                           flip=True, angle=angle, offset=origin[2], offset_xy=origin[:2],
                           exprs=exprs, limits=[], values=[]))
        doc['next_id'] += 1
    assert len(joints) == len(by_name)
    doc['assembly'] = dict(joints=joints)


def configure(doc, pitch, teeth, count, duplex):
    assert doc['format'] == 'solidcraft/90'
    if 'configs' in doc:
        # Restore the first generated ID on subsequent runs.
        doc['next_id'] = min(j['id'] for j in doc['assembly']['joints'])
    params = {p['name']: p for p in doc['params']}
    params['Ratio'] = dict(name='Ratio', unit='', expr=f'{teeth/INPUT:g}', model=False,
                           comment='Enter 1.5 for 12 to 18 teeth or 2 for 12 to 24 teeth.')
    params['Pitch']['comment'] = 'Pin spacing in mm. Controls both sprockets, all links and shaft spacing.'
    params['InputBore']['comment'] = 'Driver shaft diameter in mm.'
    params['OutputBore']['comment'] = 'Driven shaft diameter in mm.'
    params['CenterDistance']['expr'] = 'Pitch * ' + selector(*(layout(z, count)[0] for z in (18, 24)))
    params['OutputRadius']['expr'] = 'Pitch * ' + selector(radius(18), radius(24))
    doc['params'] = list(params.values())
    doc['favorites'] = ['Pitch', 'Ratio', 'InputBore', 'OutputBore']
    if duplex:
        doc['favorites'].append('RowPitch')
    pattern, = [f['pattern'] for f in doc['features'] if f['name'] == 'Output teeth']
    pattern['count'] = f'{INPUT} * Ratio'
    placements(doc, count, duplex)
    rows, identities = [], {}
    active = None
    for p, (ib, ob) in BORES.items():
        for z in WRAPS:
            name = f'{p:g} mm · {z/INPUT:g}:1 · {INPUT}T / {z}T'
            key = hashlib.sha256(f'{doc["name"]}/{name}'.encode()).digest()[:6]
            identities[str(doc['next_id'])] = int.from_bytes(key, 'big')
            rows.append(dict(id=doc['next_id'], name=name, cells=[f'{p:g}', f'{z/INPUT:g}', str(ib), str(ob)]))
            if (pitch, teeth) == (p, z):
                active = name
            doc['next_id'] += 1
    assert active
    rule = dict(id='reduction', name='Use 1.5 or 2 for this chain', enabled=True,
                enforce_on_edit=True, length_unit='mm', condition=dict(type='always'),
                effect=dict(type='allow_parameter_values', parameter='Ratio', expressions=['1.5', '2']))
    doc['configs'] = dict(active=active, columns=[dict(param=k) for k in doc['favorites'][:4]],
                          rows=rows, row_identities=identities, rules=[rule])


def configured(source, target, pitch, teeth, count, duplex):
    with zipfile.ZipFile(source) as archive, zipfile.ZipFile(target, 'w') as output:
        doc = json.loads(archive.read('document.json'))
        configure(doc, pitch, teeth, count, duplex)
        for info in archive.infolist():
            data = archive.read(info)
            if info.filename == 'document.json':
                data = json.dumps(doc, separators=(',', ':'), sort_keys=True).encode()
            output.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return doc['configs']['rows']


def main():
    with tempfile.TemporaryDirectory() as folder:
        model, switched = Path(folder)/'chain.sc', Path(folder)/'switched.sc'
        for slug, duplex in FAMILIES.items():
            root = ROOT / 'chain-drives' / slug
            for pitch in BORES:
                for teeth in WRAPS:
                    for count in (36, 40):
                        key = f'p{pitch:g}-z{INPUT}-z{teeth}-l{count}'.replace('.', '-')
                        path = root / ('model.sc' if key == 'p12-7-z12-z18-l36' else f'variants/{key}.sc')
                        rows = configured(path, model, pitch, teeth, count, duplex)
                        verify(model, pitch, teeth, count, False, duplex)
                        other, = [r for r in rows if float(r['cells'][0]) != pitch and
                                  float(r['cells'][1]) * INPUT != teeth]
                        run([dict(command='config.activate', params=dict(row=other['name'], refuse_failures=True))],
                            '--in', model, '--save', switched)
                        verify(switched, float(other['cells'][0]), int(float(other['cells'][1]) * INPUT),
                               count, True, duplex)
                        shutil.copyfile(model, path)
                        print('Checked', slug, key, flush=True)


if __name__ == '__main__':
    main()

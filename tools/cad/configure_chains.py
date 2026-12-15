"""Add native size configurations and pitch-by-pitch motion to chain_drives.py output."""
import hashlib
import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path

from chain_drives import (BORES, FAMILIES, INPUT, ROOT, WRAPS, layout, link_placements,
                          radius, verify, verify_pose)
from motion import Part, run


def selector(a, b):
    """Select the 18T or 24T placement. A native edit rule permits only these two ratios."""
    if abs(a - b) < 1e-12:
        return f'{a:.12f}'
    return f'({a:.12f} + ({b-a:.12f}) * (2 * Ratio - 3))'


def path_parameters(params, count):
    def add(name, expr, unit='', **extra):
        params[name] = dict(name=name, unit=unit, expr=expr, model=False, **extra)

    add('LinkAdvance', '0', comment='Signed pitches from home. Rounded to whole links. Try 1, 2 or -1.')
    add('Steps', 'round(LinkAdvance)')
    # Index the first pitch of the four segments, starting at the input's
    # upper contact. Derive the straight-run angle from the exact pin layout.
    def segments(teeth):
        a, b = WRAPS[teeth]
        start = a + (count - a - b) // 2
        pins = layout(teeth, count)[3]
        v = pins[a+1] - pins[a]
        return a, start, start+b, math.degrees(math.atan2(v.imag, v.real))

    lower, right, upper, slope = zip(segments(18), segments(24))
    add('LowerStart', selector(*lower))
    add('OutputStart', selector(*right))
    add('UpperStart', selector(*upper))
    add('RunAngle', selector(*slope) + ' * 1 deg', 'deg')
    add('InputPhase', '180 deg - 15 deg * LowerStart', 'deg')
    add('OutputPhase', '-15 deg * (UpperStart - OutputStart) / Ratio', 'deg')


def link_pose(index, count):
    """One rigid occurrence follows a complete loop, including reverse indexing."""
    k = f'mod(Steps + {index}, {count})'

    def segment(left, lower, right, upper):
        # if() uses zero for false. At each transition choose the outgoing
        # segment so the second pin lands exactly on the next position.
        return (f'if(max(0, LowerStart - {k}), {left}, '
                f'if(max(0, OutputStart - {k}), {lower}, '
                f'if(max(0, UpperStart - {k}), {right}, {upper})))')

    a = f'InputPhase + 30 deg * {k}'
    b = f'OutputPhase + 30 deg * ({k} - OutputStart) / Ratio'
    # The straight runs mirror each other about X. Angles on each arc
    # follow pitch chords, half a tooth ahead of the local tangent.
    return dict(
        angle=segment(f'{a} + 105 deg', 'RunAngle', f'{b} + 90 deg + 15 deg / Ratio',
                      '-180 deg - RunAngle'),
        offset_x=segment(f'InputRadius * cos({a})',
                         f'InputRadius * cos(InputPhase) + Pitch * ({k} - LowerStart) * cos(RunAngle)',
                         f'CenterDistance + OutputRadius * cos({b})',
                         f'InputRadius * cos(InputPhase) + Pitch * ({count} - {k}) * cos(RunAngle)'),
        offset_y=segment(f'InputRadius * sin({a})',
                         f'-InputRadius * sin(InputPhase) + Pitch * ({k} - LowerStart) * sin(RunAngle)',
                         f'OutputRadius * sin({b})',
                         f'InputRadius * sin(InputPhase) - Pitch * ({count} - {k}) * sin(RunAngle)'))


def placements(doc, count, duplex):
    # occurrence.move retains translations but resolves rotation expressions only once.
    # Root-relative rigid joints retain *both* and follow the selected sprocket.
    snap = dict(type='point', point=[0, 0, 0], x=[1, 0, 0], z=[0, 0, 1])
    joints = []
    by_name = {item['name']: item for item in doc['occurrences']}
    poses = {'Input sprocket:1': dict(angle='InputPhase + Steps * 30 deg'),
             'Output sprocket:1': dict(angle='OutputPhase + Steps * 30 deg / Ratio',
                                       offset_x='CenterDistance')}
    for index, name, row in link_placements(count, duplex):
        poses[name] = link_pose(index, count)
        if row:
            poses[name]['offset'] = row
    for name, exprs in poses.items():
        item = by_name[name]
        item.pop('expressed_moves', None)
        transform = item['transform']
        origin = transform[3]
        angle = math.atan2(transform[0][1], transform[0][0])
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
    path_parameters(params, count)
    doc['params'] = list(params.values())
    doc['favorites'] = ['Pitch', 'Ratio', 'InputBore', 'OutputBore']
    if duplex:
        doc['favorites'].append('RowPitch')
    doc['favorites'].append('LinkAdvance')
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


def verify_indexing(model, switched, pitch, teeth, count, duplex, other):
    check, tests = Part(), []

    def advance(value, *, edit=True):
        if edit:
            check.add('parameters.change', name='LinkAdvance', expression=str(value))
        tests.append((len(check.steps), pitch, teeth, round(value)))
        check.add('component.list')
        check.add('inspect.interference')

    for steps in (1, 2, count):
        advance(steps)
    advance(-1.8)
    check.add('config.activate', row=other['name'], refuse_failures=True)
    pitch = float(other['cells'][0])
    teeth = int(float(other['cells'][1]) * INPUT)
    advance(-1.8, edit=False)  # The size switch must preserve the current link advance.
    advance(count + 1)
    advance(0)
    results = run(check.steps, '--in', model, '--save', switched)
    for index, p, z, steps in tests:
        # run() rejects overlaps and skipped pairs. Check coverage as well.
        assert results[index+1]['checked'] == count + 2 + (count//2 if duplex else 0)
        verify_pose(results[index], p, z, count, duplex, steps)
    verify(switched, pitch, teeth, count, True, duplex)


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
                        verify_indexing(model, switched, pitch, teeth, count, duplex, other)
                        shutil.copyfile(model, path)
                        print('Checked', slug, key, flush=True)


if __name__ == '__main__':
    main()

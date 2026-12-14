"""Generate ISO nut families and their adjustable captive-nut cutters.

Run python3 tools/cad/iso_nuts.py [high-hex-nut ...] from the project root.
The first model in each table is M6. Every size includes its family's rows.
"""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from hardware import CATALOG, PLAY, RECESS, THROUGH, build, command, hexagon, mm, profile
from motion import run

ROOT = CATALOG / 'nuts'
# Coarse pitch, nominal wrench flats and ISO 273 medium clearance in mm.
SIZES = {3: (.5, 5.5, 3.4), 4: (.7, 7, 4.5), 5: (.8, 8, 5.5), 6: (1, 10, 6.6),
         8: (1.25, 13, 9), 10: (1.5, 16, 11), 12: (1.75, 18, 13.5), 14: (2, 21, 15.5),
         16: (2, 24, 17.5), 18: (2.5, 27, 20), 20: (2.5, 30, 22)}
# Plain nuts use maximum height. Insert nuts use h(max) and m(min) for the steel thread.
HIGH, GRADE_C, FLAT = 'high-hex-nut', 'grade-c-hex-nut', 'unchamfered-hex-nut'
REGULAR, THIN = 'nylon-lock-nut', 'thin-nylon-lock-nut'
FAMILIES = {
    HIGH: ('High hex nut', 'ISO 4033', {6: 5.7, 5: 5.1, 8: 7.5, 10: 9.3, 12: 12}),
    GRADE_C: ('Grade C hex nut', 'ISO 4034', {
        6: 6.4, 5: 5.6, 8: 7.9, 10: 9.5, 12: 12.2, 14: 13.9, 16: 15.9, 18: 16.9, 20: 19}),
    FLAT: ('Unchamfered thin hex nut', 'ISO 4036', {6: 3.2, 3: 1.8, 4: 2.2, 5: 2.7, 8: 4, 10: 5}),
    REGULAR: ('Nylon insert lock nut', 'ISO 7040', {
        6: (8, 4.9), 3: (4.8, 2.45), 4: (6.5, 3.3), 5: (6.95, 4.4),
        8: (9.5, 6.44), 10: (11.9, 8.04), 12: (14.9, 10.37)}),
    THIN: ('Thin nylon insert lock nut', 'ISO 10511', {
        6: (6, 2.9), 3: (3.9, 1.55), 4: (5, 1.95), 5: (5, 2.45),
        8: (6.76, 3.7), 10: (8.56, 4.7), 12: (10.23, 5.7)}),
}
CUTTER = 'CUT TOOL - Nut trap'
INSERT = 'Nylon insert'
COMMENTS = {
    'Nominal': 'Choose a metric size in Config Table to match the thread, wrench and height.',
    'Width': 'Distance between opposite wrench flats.',
    'Height': 'Axial height measured from the bearing face, including any collar.',
    'HexHeight': 'Height of the steel thread below the insert. Keep smaller than Height.',
    'Bore': 'Clearance hole for the screw.',
    'Play': 'Total extra space across both flats. Tune with a test print.',
    'Recess': 'Extra pocket depth above the nut.',
    'ThroughDepth': 'Length of the clearance hole below the pocket floor.',
}


def dimensions(kind, diameter, tool):
    _, width, clearance = SIZES[diameter]
    entry = FAMILIES[kind][2][diameter]
    h = entry[0] if isinstance(entry, tuple) else entry
    if tool:
        return dict(Bore=clearance, Width=width, Height=h)
    values = dict(Nominal=diameter, Width=width, Height=h)
    if isinstance(entry, tuple):
        values['HexHeight'] = entry[1]
    return values


def pocket():
    return [
        *hexagon('Nut trap', '(Width + Play)'),
        command('solid.extrude', name='Pocket clearance', distance='Height + Recess', body_name=CUTTER),
        command('solid.cylinder', name='Screw clearance', diameter='Bore', height='ThroughDepth',
                operation='join', base=[0, 0, '-ThroughDepth']),
        command('appearance.assign', bodies=[CUTTER], color='#0aa5c9', opacity=.35),
    ]


def nut(kind, body, values):
    d = values['Nominal']
    lock = 'HexHeight' in values
    commands = []
    if kind == FLAT:
        commands += [
            *hexagon('Wrench flats', 'Width'),
            command('solid.extrude', name='Square ends', distance='Height', body_name=body),
            command('solid.cylinder', name='Through bore', diameter='Nominal', height='Height + 2 mm',
                    operation='cut', base=[0, 0, -1]),
        ]
    else:
        # Revolve the blank before milling the flats so their chamfer lines are curved.
        section = [['Nominal/2', 0], ['Width*0.475', 0], ['Width*0.6', '-Width/8/sqrt(3)']]
        if lock:
            # A representative rolled collar retains a separate annular insert.
            # The insert follows the nominal assembled thread envelope.
            seat = 'Nominal/2 + (Width-Nominal)*0.24'
            lip = 'Nominal/2 + (Width-Nominal)*0.16'
            under_lip = '(Height-HexHeight)*0.13 - Height'
            section += [
                ['Width*0.6', 'Width/8/sqrt(3) - HexHeight'], ['Width*0.475', '-HexHeight'],
                ['Width*0.465', '(Height-HexHeight)*0.32 - Height'],
                ['Width*0.455', '(Height-HexHeight)*0.16 - Height'],
                ['Width*0.42', '-Height'], [lip, '-Height'],
                [lip, under_lip], [seat, under_lip], [seat, '-HexHeight'], ['Nominal/2', '-HexHeight'],
            ]
        else:
            section += [['Width*0.6', 'Width/8/sqrt(3) - Height'],
                        ['Width*0.475', '-Height'], ['Nominal/2', '-Height']]
        commands += [
            *profile('Turned section', section),
            command('solid.revolve', name='Turn blank', axis='Z', body_name=body),
            *hexagon('Wrench flats', 'Width', '-Height'),
            command('solid.extrude', name='Mill six flats', distance='Height*3', operation='intersect'),
        ]
    # Leaving the designation automatic lets the pitch follow a Config Table change.
    commands += [
        command('solid.thread', name='Metric coarse thread', modeled=True, tip='both',
                face=[d/2, 0, values.get('HexHeight', values['Height'])/3]),
        command('material.assign', bodies=[body], material='Steel'),
        command('appearance.assign', bodies=[body], color='#bac5d0',
                pbr=dict(metallic=.94, roughness=.31, dielectric_ior=1.5)),
    ]
    if lock:
        commands += [
            *profile('Insert section', [
                ['Nominal/2', '-HexHeight'], [seat, '-HexHeight'], [seat, under_lip],
                ['Nominal/2+(Width-Nominal)*0.05', under_lip],
                ['Nominal/2', '(Height-HexHeight)*0.2 - Height'],
            ]),
            command('solid.revolve', name='Retained insert', axis='Z', operation='new', body_name=INSERT),
            command('material.assign', bodies=[INSERT], material='Nylon'),
            command('appearance.assign', bodies=[INSERT], color='#275fbc',
                    pbr=dict(metallic=0, roughness=.54, dielectric_ior=1.5)),
        ]
    return commands


def base_model(folder, kind, tool):
    body, standard, sizes = FAMILIES[kind]
    params = dimensions(kind, 6, tool)
    if tool:
        params.update(Play=PLAY, Recess=RECESS, ThroughDepth=THROUGH)
    commands = [command('parameters.add', name=k, expression=mm(v), favorite=True,
                        comment=COMMENTS[k]) for k, v in params.items()]
    commands += pocket() if tool else nut(kind, body, params)
    commands += [command('config.configure', params=list(dimensions(kind, 6, tool))),
                 command('config.row', name='Default', rename='M6')]
    for d in sizes:
        if d != 6:
            commands.append(command('config.row', name=f'M{d}',
                                    values={k: mm(v) for k, v in dimensions(kind, d, tool).items()}))
    label = standard + ' ' + body + (' seat' if tool else '')
    return build(folder, label, dict(commands=commands))


def write_size(base, path, diameter):
    # Copy only the native document with the chosen row already active.
    with ZipFile(base) as archive:
        doc = json.loads(archive.read('document.json'))
    table = doc['configs']
    table['active'] = 'M' + str(diameter)
    row = next(r for r in table['rows'] if r['name'] == table['active'])
    params = {p['name']: p for p in doc['params']}
    for col, value in zip(table['columns'], row['cells'], strict=True):
        params[col['param']]['expr'] = value
    table['row_identities'] = {str(r['id']): int.from_bytes(
        sha256(f"{doc['name']}/{r['name']}".encode()).digest()[:6], 'big') for r in table['rows']}
    doc['name'] += f' M{diameter}'
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as archive:
        for name, data in [('document.json', doc), ('container.json', {'format': 'solidcraft-container/1'})]:
            archive.writestr(ZipInfo(name), json.dumps(data, sort_keys=True, separators=(',', ':')),
                             compress_type=ZIP_DEFLATED)


def verify(path, kind, d, tool):
    steps = [command('config.table'), command('inspect.measure')]
    if not tool:
        steps += [command('model.threads')]
    if d == 6:
        other = min(FAMILIES[kind][2])
        steps += [command('config.activate', row=f'M{other}', refuse_failures=True),
                  command('inspect.measure' if tool else 'model.threads'),
                  command('parameters.change', name='Play' if tool else 'Height',
                          expression='0.5 mm' if tool else mm(dimensions(kind, other, False)['Height'] + .5)),
                  command('inspect.measure')]
    table, measure, *results = run(steps, '--in', path)
    assert table['matches'] and table['active'] == f'M{d}'
    assert len(table['rows']) == len(FAMILIES[kind][2])
    p = dimensions(kind, d, tool)
    bodies = measure['bodies']
    assert len(bodies) == 1 + ('HexHeight' in p)
    assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies)
    width = p['Width'] + (PLAY if tool else 0)
    x, y = width / math.sqrt(3), width / 2
    box = bodies[0]['bbox']
    actual = box['min'] + box['max']
    expected = [-x, -y, -THROUGH if tool else 0, x, y, p['Height'] + (RECESS if tool else 0)]
    assert all(abs(a-b) < .001 for a, b in zip(actual, expected)), (actual, expected)
    if not tool:
        thread, = results.pop(0)['threads']
        assert thread['internal'] and thread['designation'] == f'M{d}' and thread['pitch'] == SIZES[d][0]
        assert abs(thread['end'] - thread['start'] - p.get('HexHeight', p['Height'])) < .001
    if d == 6:
        active, resized, edit, changed = results
        assert active['matches'] and not edit['errors']
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in changed['bodies'])
        target = dimensions(kind, other, tool)
        if tool:
            assert abs(changed['bodies'][0]['bbox']['max'][1] - (target['Width']+.5)/2) < .001
        else:
            assert resized['threads'][0]['designation'] == f'M{other}'
            assert abs(changed['bodies'][0]['bbox']['max'][2] - target['Height'] - .5) < .001


def models(kind, directory):
    for tool in (False, True):
        with TemporaryDirectory() as tmp:
            base = base_model(Path(tmp), kind, tool)
            for d in FAMILIES[kind][2]:
                part = 'model.sc' if d == 6 else f'variants/m{d}.sc'
                path = directory / (f'seats/m{d}.sc' if tool else part)
                write_size(base, path, d)
                verify(path, kind, d, tool)
                print('Checked', path.name, kind, 'tool' if tool else 'nut', flush=True)


def records(kind):
    body, standard, sizes = FAMILIES[kind]
    item = ROOT / kind / 'item.yml'
    header = item.read_text().partition('\nvariants:')[0].rstrip()
    assert f'name: {body}\n' in header and f'standard: {standard}\n' in header
    lines = [header, 'variants:']
    for d in sizes:
        pitch, width, bore = SIZES[d]
        dims = dimensions(kind, d, False)
        h = dims['Height']
        specs = {'Pitch': mm(pitch), 'Across flats': mm(width), 'Height': mm(h),
                 'Steel thread length': mm(dims.get('HexHeight', h)), 'Material': 'Steel'}
        if 'HexHeight' in dims:
            specs['Insert'] = 'Nylon'
        seat = {'Mating thread': f'M{d} × {pitch:g}', 'Wrench size': mm(width),
                'Pocket across flats': mm(width + PLAY), 'Pocket depth': mm(h + RECESS),
                'Clearance hole': mm(bore), 'Through depth': mm(THROUGH)}
        lines.extend([f'  - id: m{d}', f'    options: {{Thread: M{d}}}',
                      '    specs: ' + json.dumps(specs, ensure_ascii=False),
                      '    seat: ' + json.dumps(seat, ensure_ascii=False),
                      f'    seatModel: seats/m{d}.sc'])
    item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    for slug in sys.argv[1:] or FAMILIES:
        models(slug, ROOT / slug)
        records(slug)

"""Generate and check native ISO pin sizes and editable pin bore cutters."""
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from hardware import CATALOG, THROUGH, build, command, evaluate, mm, profile
from motion import run

ROOT = CATALOG / 'pins'
DOWEL, SPRING, CLEVIS = 'hardened-dowel-pin', 'heavy-spring-pin', 'clevis-pin'
HEADLESS = 'headless-clevis-pin'
FAMILIES = {
    DOWEL: ('Hardened dowel pin', 'ISO 8734', 'Hardened steel', '#9caac0'),
    SPRING: ('Heavy-duty slotted spring pin', 'ISO 8752', 'Spring steel', '#606e80'),
    CLEVIS: ('Headed clevis pin', 'ISO 2341', 'Steel', '#b7c2d0'),
    HEADLESS: ('Headless clevis pin', 'ISO 2340', 'Steel', '#b7c2d0'),
}
# Millimetres. All families open at 6 × 20. The headed clevis pin length excludes the head.
LENGTHS = {6: (20, 16, 24, 30, 40), 2: (8, 12, 16), 3: (10, 16, 20), 4: (12, 16, 20),
           5: (16, 20, 30), 8: (20, 30, 40), 10: (24, 30, 40), 12: (30, 40, 50), 16: (40, 50, 60)}
# ISO 8734 type A, plain ends. Axial length c of each 15-degree lead.
LEADS = {2: .35, 3: .5, 4: .63, 5: .8, 6: 1.2, 8: 1.6, 10: 2, 12: 2.5}
# ISO 8752, wall s and midpoint of the permissible chamfer length a.
SLEEVES = {2: (.4, .45), 3: (.6, .6), 4: (.8, .75), 5: (1, 1),
           6: (1.2, 1.3), 8: (1.5, 1.8), 10: (2, 2.2), 12: (2.5, 2.2)}
# ISO 2341 type B. dk, k, d1, le (min), c (max), e.
# ISO 2340 type B shares d1, le and c for the diameters below.
HEADS = {3: (5, 1, .8, 1.6, 1, .5), 4: (6, 1, 1, 2.2, 1, .5),
         5: (8, 1.6, 1.2, 2.9, 2, 1), 6: (10, 2, 1.6, 3.2, 2, 1),
         8: (14, 3, 2, 3.5, 2, 1), 10: (18, 4, 3.2, 4.5, 2, 1),
         12: (20, 4, 3.2, 5.5, 3, 1.6), 16: (25, 4.5, 4, 6, 3, 1.6)}
COMMENTS = {
    'Diameter': 'Nominal shank diameter. Select a table row to update all matching dimensions.',
    'Length': 'Overall length measured along the pin axis.',
    'Lead': 'Axial length of each tapered entry.',
    'Wall': 'Radial thickness of the rolled sleeve.',
    'Slot': 'Illustrative open gap at the installed diameter. Set to suit the actual pin.',
    'HeadDiameter': 'Outside diameter of the head.',
    'HeadHeight': 'Thickness from the bearing face to the top of the head.',
    'HeadChamfer': 'Axial and radial leg of the 45 degree chamfer on the head.',
    'HoleDiameter': 'Transverse hole for the split pin.',
    'EndDistance': 'Distance from the tip to the centre of the split pin hole.',
    'Allowance': 'Total adjustment to the nominal hole diameter for your fit.',
    'ThroughDepth': 'Cutting depth from the mounting face along positive Z.',
}


def configurations(kind, tool):
    supported = {DOWEL: LEADS, SPRING: SLEEVES, CLEVIS: HEADS, HEADLESS: HEADS}[kind]
    for d, lengths in LENGTHS.items():
        if d not in supported:
            continue
        if tool:
            yield f'Ø{d}', dict(Diameter=d)
            continue
        for length in lengths:
            values = dict(Diameter=d, Length=length)
            if kind == DOWEL:
                values['Lead'] = LEADS[d]
            elif kind == SPRING:
                wall, lead = SLEEVES[d]
                values.update(Wall=wall, Slot=wall/4, Lead=lead)
            else:
                head, height, hole, end, lead, chamfer = HEADS[d]
                if kind == CLEVIS:
                    values.update(HeadDiameter=head, HeadHeight=height)
                values.update(HoleDiameter=hole, EndDistance=end, Lead=lead)
                if kind == CLEVIS:
                    values['HeadChamfer'] = chamfer
            yield f'Ø{d} × {length}', values


def split_pin_hole(name, position):
    return command('solid.cylinder', name=name, diameter='HoleDiameter', axis='X',
                   base=['-Diameter', 0, position], height='2 * Diameter', operation='cut')


def geometry(kind, name):
    radius = 'Diameter/2'
    if kind in (DOWEL, HEADLESS):
        angle = 15 if kind == DOWEL else 30
        end = f'Diameter/2 - Lead*tan({angle} deg)'
        section = 'Dowel section' if kind == DOWEL else 'Clevis pin section'
        steps = [
            *profile(section, [[0, 0], [end, 0], [radius, '-Lead'],
                               [radius, 'Lead-Length'], [end, '-Length'], [0, '-Length']]),
            command('solid.revolve', name='Cylindrical land and two leads', axis='Z', body_name=name)]
        if kind == HEADLESS:
            steps += [split_pin_hole('First split pin hole', 'EndDistance'),
                      split_pin_hole('Second split pin hole', 'Length - EndDistance')]
        return steps
    if kind == SPRING:
        bore, end = 'Diameter/2 - Wall', 'Diameter/2 - Wall/2'
        return [
            *profile('Installed section', [[bore, 0], [end, 0], [radius, '-Lead'],
                                           [radius, 'Lead-Length'], [end, '-Length'], [bore, '-Length']]),
            command('solid.revolve', name='Rolled sleeve', axis='Z', body_name=name),
            command('solid.box', name='Open slot', operation='cut', corner=[0, '-Slot/2', -1],
                    length='Diameter/2 + 1 mm', width='Slot', height='Length + 2 mm')]
    return [
        *profile('Clevis pin section', [
            [0, 'HeadHeight'], ['HeadDiameter/2 - HeadChamfer', 'HeadHeight'],
            ['HeadDiameter/2', 'HeadHeight - HeadChamfer'], ['HeadDiameter/2', 0],
            [radius, 0], [radius, 'Lead-Length'],
            ['Diameter/2 - Lead*tan(30 deg)', '-Length'], [0, '-Length']]),
        command('solid.revolve', name='Integral head and shank', axis='Z', body_name=name),
        split_pin_hole('Split pin hole', 'Length - EndDistance')]


def template(temp, kind, tool, rows):
    name, standard, material, color = FAMILIES[kind]
    first, values = rows[0]
    comments = COMMENTS.copy()
    if kind == CLEVIS:
        comments['Length'] = 'Length under the head. The cross hole stays EndDistance from the tip.'
    if kind == HEADLESS:
        comments['EndDistance'] = 'Each end face to the nearest hole center. Spacing is Length - 2 * EndDistance.'
        comments['HoleDiameter'] = 'Common diameter of both transverse split pin holes.'
    if tool:
        values = dict(**values, Allowance=0, ThroughDepth=THROUGH)
        comments['Diameter'] = 'Nominal pin diameter. The cutter adds Allowance once.'
    steps = [command('parameters.add', name=k, expression=mm(v), comment=comments[k], favorite=True)
             for k, v in values.items()]
    if tool:
        cutter = 'CUT TOOL - Pin bore'
        steps += [command('solid.cylinder', name='Mounting bore', body_name=cutter,
                          diameter='Diameter + Allowance', height='ThroughDepth'),
                  command('appearance.assign', bodies=[cutter], color='#0aa5c9', opacity=.35)]
    else:
        steps += geometry(kind, name)
        if material != 'Steel':
            steps.append(command('material.create', name=material, density_g_cm3=7.85, color=color))
        steps += [command('material.assign', bodies=[name], material=material),
                  command('appearance.assign', bodies=[name], color=color,
                          pbr=dict(metallic=.94, roughness=.36, dielectric_ior=1.5))]
    steps += [command('config.configure', params=list(rows[0][1])),
              command('config.row', name='Default', rename=first)]
    for label, dims in rows[1:]:
        steps.append(command('config.row', name=label, values={k: mm(x) for k, x in dims.items()}))
    base = build(temp, standard + ' ' + name + (' bore tool' if tool else ''), dict(commands=steps))
    report = evaluate(base)
    assert all(not step['error'] and not step['warning'] for step in report['timeline'])
    assert all(sk['dof'] == 0 and sk['wires_ok'] for sk in report['sketches'])
    with ZipFile(base) as archive:
        doc = json.loads(archive.read('document.json'))
    doc['configs']['row_identities'] = {
        str(r['id']): int.from_bytes(sha256(f"{doc['name']}/{r['name']}".encode()).digest()[:6], 'big')
        for r in doc['configs']['rows']}
    return doc


def write_size(doc, path, label, values):
    active = dict(doc, name=doc['name'] + ' ' + label)
    active['configs'] = dict(doc['configs'], active=label)
    active['params'] = [dict(p, expr=mm(values[p['name']])) if p['name'] in values else p
                        for p in doc['params']]
    path.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(path, 'w') as archive:
        for key, data in [('document.json', active), ('container.json', {'format': 'solidcraft-container/1'})]:
            archive.writestr(ZipInfo(key), json.dumps(data, ensure_ascii=False, sort_keys=True,
                                                      separators=(',', ':')), compress_type=ZIP_DEFLATED)


def check_body(measurement, dims, tool):
    body, = measurement['bodies']
    assert body['closed'] and body['volume_mm3'] > 0
    faces = body['face_types']
    if not tool:
        assert faces['cone'] == 2
        assert faces['cylinder'] == (3 if 'HoleDiameter' in dims else 2 if 'Slot' in dims else 1)
    radius = (dims.get('HeadDiameter', dims['Diameter']) + dims.get('Allowance', 0))/2
    xmax = sqrt(radius**2 - (dims.get('Slot', 0)/2)**2)
    length = dims.get('ThroughDepth', THROUGH) if tool else dims['Length']
    expected = [-radius, -radius, -dims.get('HeadHeight', 0), xmax, radius, length]
    actual = body['bbox']['min'] + body['bbox']['max']
    assert all(abs(a-b) < .001 for a, b in zip(actual, expected)), (actual, expected)


def verify(path, rows, index, tool):
    label, dims = rows[index]
    steps = [command('config.table'), command('inspect.measure'), command('inspect.holes')]
    if index == 0:
        other, target = rows[-1]
        changes = {'ThroughDepth': 32, 'Allowance': .2} if tool else {'Length': target['Length'] + 2.5}
        if 'EndDistance' in target:
            changes['EndDistance'] = target['EndDistance'] + 1
        steps += [command('config.activate', row=other, refuse_failures=True), command('inspect.measure'),
                  command('parameters.change', changes={k: mm(v) for k, v in changes.items()}),
                  command('inspect.measure'), command('inspect.holes')]
    table, result, holes, *edits = run(steps, '--in', path)
    assert table['matches'] and table['active'] == label and len(table['rows']) == len(rows)
    check_body(result, dims, tool)
    check_holes(holes, dims)
    if edits:
        activated, resized, edited, changed, changed_holes = edits
        assert activated['matches'] and not edited['errors']
        check_body(resized, target, tool)
        check_body(changed, dict(target, **changes), tool)
        check_holes(changed_holes, dict(target, **changes))


def check_holes(report, dims):
    if 'EndDistance' in dims:
        positions = [dims['Length'] - dims['EndDistance']]
        if 'HeadDiameter' not in dims:
            positions.insert(0, dims['EndDistance'])
            assert positions[1] - positions[0] > dims['HoleDiameter']
        holes = sorted(report['holes'], key=lambda hole: hole['center'][2])
        for hole, z in zip(holes, positions, strict=True):
            assert hole['through'] and abs(hole['axis'][0]) == 1
            assert abs(hole['diameter'] - dims['HoleDiameter']) < .001
            assert abs(hole['center'][2] - z) < .001
    elif 'Wall' in dims:
        bore, = report['holes']
        assert abs(bore['diameter'] - (dims['Diameter'] - 2 * dims['Wall'])) < .001
    else:
        assert not report['holes']


def record(kind, dims):
    d, length = dims['Diameter'], dims['Length']
    specs = {'Material': FAMILIES[kind][2], 'Lead length': mm(dims['Lead'])}
    seat = {'Nominal hole': mm(d), 'Tool depth': mm(THROUGH)}
    if kind == DOWEL:
        specs.update({'Type': 'A', 'Pin tolerance': 'm6', 'End angle': '15°'})
        seat['Straight land'] = mm(length - 2*dims['Lead'])
    elif kind == SPRING:
        specs.update({'Wall thickness': mm(dims['Wall']), 'Modeled slot': mm(dims['Slot'])})
        seat.update({'Hole tolerance': 'H12', 'Installed bore': mm(d - 2*dims['Wall'])})
    elif kind == HEADLESS:
        specs.update({'Type': 'B', 'Pin tolerance': 'h11', 'End angle': '30°', 'Cross holes': '2'})
        seat.update({'Split pin hole': mm(dims['HoleDiameter']), 'Hole tolerance': 'H13',
                     'Hole center from end': mm(dims['EndDistance']),
                     'Hole center spacing': mm(length - 2*dims['EndDistance'])})
    else:
        specs.update({'Type': 'B', 'Pin tolerance': 'h11', 'Head diameter': mm(dims['HeadDiameter']),
                      'Head height': mm(dims['HeadHeight']), 'Overall length': mm(length + dims['HeadHeight'])})
        seat.update({'Split pin hole': mm(dims['HoleDiameter']), 'Hole tolerance': 'H13',
                     'Hole center from tip': mm(dims['EndDistance']),
                     'Hole center from head': mm(length - dims['EndDistance'])})
    return dict(id=f'd{d}-{length}', options={'Diameter': mm(d), 'Length': mm(length)}, specs=specs,
                seat=seat, seatModel=f'seats/d{d}.sc')


def generate(kind):
    folder = ROOT / kind
    item = folder / 'item.yml'
    header = item.read_text().partition('\nvariants:')[0].rstrip()
    assert f'name: {FAMILIES[kind][0]}\n' in header and f'standard: {FAMILIES[kind][1]}\n' in header
    lines = [header, 'variants:']
    for tool in (False, True):
        rows = list(configurations(kind, tool))
        with TemporaryDirectory() as temp:
            doc = template(Path(temp), kind, tool, rows)
        for index, (label, dims) in enumerate(rows):
            if tool:
                file = f"seats/d{dims['Diameter']}.sc"
            else:
                row = record(kind, dims)
                lines.append('  - ' + json.dumps(row, ensure_ascii=False))
                file = 'model.sc' if not index else f"variants/{row['id']}.sc"
            write_size(doc, folder / file, label, dims)
            verify(folder / file, rows, index, tool)
        print(kind, len(rows), 'cutters' if tool else 'pins', 'verified', flush=True)
    item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    for slug in sys.argv[1:] or FAMILIES:
        generate(slug)

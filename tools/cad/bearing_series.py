"""Generate a family of dimension-driven bearings and their matching housing tools."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from hardware import mm
from motion import ROOT, Part, run, validate_size

NOTES = {
    'Bore': 'Nominal shaft diameter. Choose a bearing number in Config Table first.',
    'OuterDiameter': 'Nominal outside diameter. Check the housing fit independently.',
    'Width': 'Overall axial envelope. Change the other ring widths together when available.',
    'FlangeDiameter': 'Largest diameter across the flange. OuterDiameter sets the housing bore.',
    'FlangeThickness': 'Axial flange height included in Width. The housing seat ends below the flange.',
    'SeatDiameter': 'Outside diameter of the selected bearing before fit adjustment.',
    'SeatDepth': 'Nominal pocket depth. Set the shoulder position for the actual housing.',
    'DiameterAllowance': 'Added once to SeatDiameter. A positive value enlarges the pocket.',
}


def seat():
    p = Part(SeatDiameter=1, SeatDepth=1, DiameterAllowance='0 mm')
    name = 'CUT TOOL - Housing seat'
    p.cylinder('Bearing pocket', 'SeatDiameter + DiameterAllowance', 'SeatDepth', body_name=name)
    p.finish(name, '#0aa5c9')
    return p


def template(model, name, table, directory):
    first, dims = next(iter(table.items()))
    for step in model.steps:
        if step['command'] != 'parameters.add':
            continue
        params = step['params']
        key = params['name']
        params['favorite'] = key in dims or key == 'DiameterAllowance'
        if key in dims:
            params['expression'] = mm(dims[key])
        if key in NOTES:
            params['comment'] = NOTES[key]
    model.add('config.configure', params=list(dims))
    model.add('config.row', name='Default', rename=first)
    for label, values in list(table.items())[1:]:
        assert list(values) == list(dims)
        model.add('config.row', name=label, values={k: mm(v) for k, v in values.items()})
    path = directory / 'template.sc'
    run(model.steps, '--save', path)
    doc = read(path)
    doc['name'] = name
    doc['configs']['row_identities'] = {
        str(row['id']): int.from_bytes(sha256(f"{name}/{row['name']}".encode()).digest()[:6], 'big')
        for row in doc['configs']['rows']}
    return doc


def activate(doc, code, dims, path):
    active = dict(doc, name=f"{doc['name']} {code}")
    active['configs'] = dict(doc['configs'], active=code)
    active['params'] = [dict(p, expr=mm(dims[p['name']])) if p['name'] in dims else p
                        for p in doc['params']]
    write(path, active)


def verify(path, code, table, switch=None, tool=False):
    od, width = ('SeatDiameter', 'SeatDepth') if tool else ('OuterDiameter', 'Width')
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    if switch:
        if not tool:
            p.add('inspect.interference')
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('parameters.change', changes={width: mm(table[switch][width]+.1)})
        p.add('inspect.measure')
    active, initial, *edits = run(p.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)
    def check(report, key, delta=0):
        count = report['body_count']
        assert count > 0
        diameter = table[key].get('FlangeDiameter', table[key][od])
        validate_size(report, diameter, table[key][width]+delta, 1 if tool else count)
    check(initial, code)
    if switch:
        activated, changed, edit, resized = edits[-4:]
        assert activated['matches'] and not edit['errors'], (code, switch, edit)
        check(changed, switch)
        check(resized, switch, .1)


def build_series(slug, rows, geometry, *, seat_depth='Width', ids=None, extra_specs=None):
    """Rows contain number, d, D, B and optionally a dictionary of extra dimensions."""
    folder = ROOT / 'bearings' / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = next(line[6:] for line in header.splitlines() if line.startswith('name: '))
    lines = [header, 'variants:']
    table = {}
    for number, bore, od, width, *extra in rows:
        assert 0 < bore < od and width > 0 and str(number) not in table
        table[str(number)] = dict(Bore=bore, OuterDiameter=od, Width=width, **(extra[0] if extra else {}))
    codes = list(table)
    first = rows[0]
    file_ids = set()
    with TemporaryDirectory() as temp:
        root = Path(temp)
        part = geometry(*first[1:4], **(first[4] if len(first) > 4 else {}))
        doc = template(part, name, table, root)
        if seat_depth:
            pockets = {}
            for code, dims in table.items():
                depth = (dims['Width'] - dims['FlangeThickness']
                         if seat_depth == 'Width - FlangeThickness' else dims[seat_depth])
                assert 0 < depth <= dims['Width']
                pockets[code] = dict(SeatDiameter=dims['OuterDiameter'], SeatDepth=depth)
            cutter = template(seat(), name + ' seat', pockets, root)
        for i, (code, dims) in enumerate(table.items()):
            key = (ids or {}).get(code, re.sub('[^a-z0-9]', '', code.lower()))
            assert key not in file_ids and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', key)
            file_ids.add(key)
            model = root / ('model.sc' if i == 0 else f'variants/{key}.sc')
            model.parent.mkdir(exist_ok=True)
            activate(doc, code, dims, model)
            switch = codes[-1] if i == 0 else codes[0] if i == len(table)-1 else None
            verify(model, code, table, switch)
            bore, od, width = (mm(dims[k]) for k in ('Bore', 'OuterDiameter', 'Width'))
            specs = {'Bore': bore, 'Outside diameter': od, 'Width': width, 'Material': 'Steel'}
            specs.update(extra_specs or {})
            for k, x in list(dims.items())[3:]:
                label = re.sub(r'(?<!^)(?=[A-Z])', ' ', k).capitalize()
                specs[label] = mm(x)
            variant = dict(id=key, options={'Bearing number': code}, specs=specs)
            if seat_depth:
                variant['seatModel'] = f'seats/{key}.sc'
                variant['seat'] = {'Shaft diameter': bore, 'Housing bore': od, 'Seat width': mm(pockets[code]['SeatDepth'])}
                tool = root / variant['seatModel']
                tool.parent.mkdir(exist_ok=True)
                activate(cutter, code, pockets[code], tool)
                verify(tool, code, pockets, switch, True)
            else:
                variant['seat'] = {'Shaft diameter': bore, 'Axial space': width}
            lines.append('  - ' + json.dumps(variant, ensure_ascii=False))
            print('Checked', slug, code, flush=True)
        for source in root.rglob('*.sc'):
            if source.name == 'template.sc':
                continue
            target = folder / source.relative_to(root)
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(source.read_bytes())
        item.write_text('\n'.join(lines) + '\n')

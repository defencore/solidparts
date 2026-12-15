"""Generate and verify the SolidCraft files for shaft couplings and adapters.

Run python3 tools/cad/couplings.py [item-name ...] from the checkout.
"""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import mm
from motion import ROOT, Part, STEEL, run, validate_size
from special_bearings import polymer


def lock(p, name, radius, z):
    # The holes carry native thread designations. Fasteners are separate parts.
    p.add('solid.hole', name=name, position=[0, radius + ' + 1 mm', z],
          direction=[0, -1, 0], depth=radius, thread='M4', thread_class='6H', modeled=False)


def stepped(p, d, body):
    p.cylinder('Turned blank', 'Outside', 'Length', body_name=body)
    p.bore('Length', 'min(InputBore, OutputBore) - 1 mm')
    p.cylinder('Input seat', 'InputBore', 'SeatDepth + 1 mm', -1, 'cut')
    p.cylinder('Output seat', 'OutputBore', 'SeatDepth + 1 mm', 'Length - SeatDepth', 'cut')
    p.chamfer('Entry chamfers', [(d['InputBore'], 0), (d['OutputBore'], d['Length']),
                                (d['Outside'], 0), (d['Outside'], d['Length'])], '.4 mm')


def split_clamp(d):
    p = Part(**d, SeatDepth='Length / 2 - 1 mm', Slit=1.2,
             BoltOffset='(Outside + max(InputBore, OutputBore)) / 4', HeadLand=3)
    stepped(p, d, 'Split sleeve')
    p.add('solid.box', operation='cut', name='Axial split', length='Outside/2 + 1 mm',
          width='Slit', height='Length + 2 mm', corner=[0, '-Slit/2', -1])
    for end, z in [('Input', 'Length / 4'), ('Output', 'Length * 0.75')]:
        p.add('solid.cylinder', name=end + ' screw clearance', operation='cut', diameter=4.5,
              axis='Y', height='Outside / 2', base=['BoltOffset', 0, z])
        p.add('solid.cylinder', name=end + ' counterbore', operation='cut', diameter=7.8,
              axis='Y', height='Outside / 2', base=['BoltOffset', 'HeadLand', z])
        p.add('solid.hole', name=end + ' clamp thread', position=['BoltOffset', '-Slit/2', z],
              direction=[0, -1, 0], thread='M4', thread_class='6H', modeled=False)
    p.finish('Split sleeve', '#626d7b', material='Aluminum')
    return p


def slit_beam(d):
    p = Part(**d, SeatDepth='Length / 4', Slit='Length / 32', Web='Outside * 0.17')
    stepped(p, d, 'Beam coupling')
    for i, (axis, sign) in enumerate([(0, 1), (0, -1), (1, 1), (1, -1)] * 2):
        span = ['Outside + 2 mm'] * 2
        corner = ['-Outside / 2 - 1 mm'] * 2
        span[axis] = 'Outside - Web + 1 mm'
        if sign == 1:
            corner[axis] = '-Outside / 2 + Web'
        corner.append(f'SeatDepth + Length * {i + 1} / 18 - Slit / 2')
        p.add('solid.box', name=f'Flexure slit {i + 1}', operation='cut', length=span[0],
              width=span[1], height='Slit', corner=corner)
    lock(p, 'Input lock', 'Outside / 2', 'SeatDepth / 2')
    lock(p, 'Output lock', 'Outside / 2', 'Length - SeatDepth / 2')
    p.finish('Beam coupling', '#bec6d3', material='Aluminum')
    return p


def oldham(d):
    p = Part(**d, DiscThickness='Length * 0.22', Gap=.2,
             HubLength='(Length - DiscThickness) / 2 - Gap', TongueWidth='Outside / 5',
             TongueSpan='Outside * 0.91', TongueHeight='HubLength / 4', SideClearance=.1)
    # Opposite hub slots are perpendicular and have independent shaft seats.
    for end, base, face, z in [
            ('Input', 0, 'HubLength - TongueHeight', 'HubLength / 3'),
            ('Output', 'Length - HubLength', 'Length - HubLength - 1 mm', 'Length - HubLength / 3')]:
        name = end + ' hub'
        p.cylinder(end + ' blank', 'Outside', 'HubLength', base, body_name=name)
        p.bore('Length', end + 'Bore', targets=[name])
        lock(p, end + ' lock', 'Outside / 2', z)
        x, y = 'Outside + 2 mm', 'TongueWidth + 2 * SideClearance'
        if end == 'Output':
            x, y = y, x
        p.add('solid.box', name=end + ' slot', operation='cut', targets=[name],
              length=x, width=y, height='TongueHeight + 1 mm',
              corner=[f'-({x}) / 2', f'-({y}) / 2', face])
    p.finish(['Input hub', 'Output hub'], STEEL, material='Aluminum')
    p.cylinder('Sliding disc', 'Outside', 'DiscThickness', 'HubLength + Gap', body_name='Slider')
    for end, x, y, z in [('Input', 'TongueSpan', 'TongueWidth', 'HubLength + Gap - TongueHeight'),
                         ('Output', 'TongueWidth', 'TongueSpan', 'HubLength + Gap + DiscThickness')]:
        p.add('solid.box', name=end + ' tongue', operation='join', targets=['Slider'],
              length=x, width=y, height='TongueHeight', corner=[f'-{x} / 2', f'-{y} / 2', z])
    polymer(p, ['Slider'], 'Acetal', '#0c89c9', 1.41)
    return p


def reducing_sleeve(d):
    p = Part(**d, LipThickness='Length / 10', FlangeDiameter='Outside + 4 mm',
             Slit='Bore * 0.05 + 0.3 mm')
    p.cylinder('Socket fit', 'Outside', 'Length - LipThickness', body_name='Reducing sleeve')
    p.cylinder('Retaining lip', 'FlangeDiameter', 'LipThickness', 'Length - LipThickness', 'join')
    p.bore('Length')
    p.chamfer('Lead-ins', [(d['Outside'], 0), (d['Bore'], 0), (d['Bore'], d['Length']),
                           (d['Outside'] + 4, d['Length'])], '0.2 mm')
    p.add('solid.box', operation='cut', name='Compression gap', length='FlangeDiameter / 2 + 1 mm',
          width='Slit', height='Length + 2 mm', corner=[0, '-Slit / 2', -1])
    p.finish('Reducing sleeve', '#cda668', material='Brass')
    return p


def flange_hub(d):
    p = Part(**d, BoltCircle='(FlangeDiameter + Outside) / 2')
    p.cylinder('Mounting flange', 'FlangeDiameter', 'FlangeThickness', body_name='Flange hub')
    p.cylinder('Raised hub', 'Outside', 'Length - FlangeThickness', 'FlangeThickness', 'join')
    p.chamfer('Rim breaks', [(d['FlangeDiameter'], 0), (d['FlangeDiameter'], d['FlangeThickness']),
                             (d['Outside'], d['Length'])], '0.5 mm')
    p.add('solid.cylinder', name='Mounting hole', operation='cut', diameter='BoltHole',
          height='FlangeThickness + 2 mm', base=['BoltCircle / 2', 0, -1])
    p.add('solid.pattern.circular', name='Four mounting holes', features=['Mounting hole'], axis='Z', count=4)
    p.bore('Length')
    lock(p, 'Shaft lock', 'Outside / 2', '(Length + FlangeThickness) / 2')
    p.finish('Flange hub', STEEL)
    return p


def shaft_extension(d):
    p = Part(**d, SocketDepth='Length - JournalLength - 3 mm')
    # The shaft seat ends at the shoulder. Keep it ahead of the journal in the timeline.
    p.cylinder('Socket', 'Outside', 'SocketDepth', body_name='Shaft extension')
    p.bore('SocketDepth')
    lock(p, 'Socket lock', 'Outside / 2', 'SocketDepth / 2')
    p.cylinder('Shoulder', 'Outside', '3 mm', 'SocketDepth', 'join')
    p.cylinder('Output journal', 'Journal', 'JournalLength', 'Length - JournalLength', 'join')
    p.chamfer('Entry and end breaks', [(d['Outside'], 0), (d['Outside'], d['Length'] - d['JournalLength']),
                                       (d['Journal'], d['Length'])], '0.5 mm')
    p.finish('Shaft extension', STEEL)
    return p


# Input bore, output bore, body OD and overall length in mm.
PAIRS = [(8, 10, 30, 40), (5, 8, 26, 32), (6, 8, 26, 32), (8, 8, 26, 32),
         (10, 10, 30, 40), (10, 12, 32, 42), (12, 14, 34, 46), (14, 16, 38, 50),
         (16, 20, 44, 60), (20, 20, 44, 60)]
COUPLINGS = [dict(InputBore=a, OutputBore=b, Outside=od, Length=l) for a, b, od, l in PAIRS]

SLEEVES = [dict(Bore=b, Outside=od, Length=l) for b, od, l in
           [(8, 12, 22), (3, 5, 12), (5, 8, 16), (6, 8, 16), (8, 10, 20), (10, 12, 22),
            (12, 16, 25), (14, 16, 25), (16, 20, 30), (20, 25, 36), (25, 30, 42)]]
FLANGES = [dict(Bore=b, Outside=od, FlangeDiameter=fd, Length=l, FlangeThickness=t, BoltHole=h)
           for b, od, fd, l, t, h in [(8, 20, 40, 20, 5, 4.5), (5, 16, 32, 16, 4, 3.4),
                                       (6, 18, 34, 18, 4, 3.4), (10, 22, 42, 22, 5, 4.5),
                                       (12, 26, 48, 24, 6, 5.5), (14, 28, 50, 26, 6, 5.5),
                                       (16, 32, 56, 28, 7, 6.6), (20, 36, 62, 32, 8, 6.6)]]
EXTENSIONS = [dict(Bore=b, Journal=j, Outside=od, Length=l, JournalLength=jl)
              for b, j, od, l, jl in [(8, 10, 20, 46, 25), (5, 6, 16, 35, 18), (6, 8, 18, 40, 21),
                                       (10, 12, 22, 50, 27), (12, 10, 24, 54, 28), (14, 12, 26, 60, 30),
                                       (16, 14, 30, 66, 33), (20, 16, 36, 76, 38)]]

ITEMS = {
    'split-clamp-coupling': (split_clamp, COUPLINGS),
    'slit-beam-coupling': (slit_beam, COUPLINGS),
    'oldham-coupling': (oldham, COUPLINGS),
    'shaft-reducing-sleeve': (reducing_sleeve, SLEEVES),
    'flange-hub-adapter': (flange_hub, FLANGES),
    'shaft-extension-adapter': (shaft_extension, EXTENSIONS),
}


def variant(build, d):
    length = d['Length']
    specs = {'Length': mm(length)}
    if 'InputBore' in d:
        options = {'Input bore': mm(d['InputBore']), 'Output bore': mm(d['OutputBore'])}
        specs['Outside diameter'] = mm(d['Outside'])
        specs['Material'] = 'Aluminum'
        if build is oldham:
            specs['Material'] = 'Aluminum / acetal'
            specs['Disc thickness'] = mm(length * .22)
            depth = (length * .39 - .2) * .75
        elif build is split_clamp:
            depth = length / 2 - 1
            specs['Split width'] = '1.2 mm'
        else:
            depth = length / 4
            specs['Slit width'] = mm(length / 32)
        seat = {'Seat depth per side': mm(depth),
                'Clamp screws' if build is split_clamp else 'Set screws': '2 × M4'}
    else:
        options = {'Bore': mm(d['Bore'])}
        specs['Material'] = 'Steel'
        if build is reducing_sleeve:
            options['Outside diameter'] = mm(d['Outside'])
            specs.update({'Lip diameter': mm(d['Outside'] + 4), 'Lip thickness': mm(length / 10),
                          'Material': 'Brass'})
            seat = {'Hub bore': mm(d['Outside']), 'Insertion depth': mm(length * .9)}
        elif build is flange_hub:
            specs.update({'Hub diameter': mm(d['Outside']), 'Flange diameter': mm(d['FlangeDiameter']),
                          'Flange thickness': mm(d['FlangeThickness'])})
            seat = {'Bolt circle': mm((d['FlangeDiameter'] + d['Outside']) / 2),
                    'Mounting holes': '4 × Ø' + mm(d['BoltHole']), 'Set screw': 'M4'}
        else:
            options['Journal diameter'] = mm(d['Journal'])
            specs.update({'Hub diameter': mm(d['Outside']), 'Journal length': mm(d['JournalLength'])})
            seat = {'Socket depth': mm(length - d['JournalLength'] - 3), 'Set screw': 'M4'}
    values = [v.removesuffix(' mm') for v in options.values()]
    return dict(id='d' + '-'.join(values), options=options, specs=specs, seat=seat)


def verify(path, code, table, build, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    if build is oldham:
        p.add('inspect.interference')
    seats = {
        split_clamp: {'Split sleeve': ['InputBore', 'OutputBore']},
        slit_beam: {'Beam coupling': ['InputBore', 'OutputBore']},
        oldham: {'Input hub': ['InputBore'], 'Output hub': ['OutputBore']},
        reducing_sleeve: {'Reducing sleeve': ['Bore']},
        flange_hub: {'Flange hub': ['Bore']},
        shaft_extension: {'Shaft extension': ['Bore', 'Journal']},
    }[build]
    for body in seats:
        p.add('model.faces', body=body)
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('parameters.change', changes={'Length': mm(table[switch]['Length'] + .5)})
        p.add('inspect.measure')
    active, initial, *rest = run(p.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)
    # Check the actual concentric faces, in addition to the parameter table.
    reports = (r for r in rest if 'faces' in r)
    for (body, params), report in zip(seats.items(), reports, strict=True):
        cylinders = [f['cylinder'] for f in report['faces'] if 'cylinder' in f]
        for param in params:
            expected = table[code][param]
            assert any(abs(2 * c['radius'] - expected) < .001 and abs(c['axis'][2]) > .999
                       and max(map(abs, c['origin'][:2])) < .001 for c in cylinders), (body, param, expected)

    def check(report, dims, edit=0):
        diameter = dims.get('FlangeDiameter', dims['Outside'])
        if build is reducing_sleeve:
            diameter += 4
        validate_size(report, diameter, dims['Length'] + edit, 3 if build is oldham else 1)

    check(initial, table[code])
    if switch:
        check(rest[-1], table[switch], .5)


def generate(slug):
    build, rows = ITEMS[slug]
    root = ROOT / ('couplings' if rows is COUPLINGS else 'adapters') / slug
    item = root / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    title = header.splitlines()[0].split(': ', 1)[1]
    variants = [variant(build, row) for row in rows]
    table = {' × '.join(v['options'].values()): row for v, row in zip(variants, rows)}
    assert len(table) == len(rows)
    with TemporaryDirectory() as tmp:
        doc = template(build(rows[0]), title, table, Path(tmp))
    notes = {
        'Bore': 'Nominal shaft size at the socket.',
        'InputBore': 'Shaft size at the Z = 0 end.',
        'OutputBore': 'Shaft size at the Z = Length end.',
        'Length': 'Total axial length including any flange or journal.',
        'FlangeDiameter': 'Largest diameter across the flange or lip.',
        'FlangeThickness': 'Axial flange height included in Length.',
        'Journal': 'Outside diameter of the projecting shaft.',
    }
    for param in doc['params']:
        if param['name'] in notes:
            param['comment'] = notes[param['name']]
    (root / 'variants').mkdir(exist_ok=True)
    for i, (v, code) in enumerate(zip(variants, table)):
        path = root / ('variants/' + v['id'] + '.sc' if i else 'model.sc')
        activate(doc, code, table[code], path)
        switch = next(reversed(table)) if i == 0 else next(iter(table)) if i == len(rows)-1 else None
        verify(path, code, table, build, switch)
    item.write_text(header + '\nvariants:\n' + ''.join(
        '  - ' + json.dumps(v, ensure_ascii=False) + '\n' for v in variants))
    print(f'{slug}: {len(rows)} models verified', flush=True)


if __name__ == '__main__':
    for slug in sys.argv[1:] or ITEMS:
        generate(slug)

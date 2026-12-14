"""Generate editable ISO washer models and catalog sizes."""
import json
from math import dist, isclose, pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from hardware import CATALOG, build, command, mm, profile
from iso_nuts import write_size
from motion import run

ROOT = CATALOG / 'washers'
CHAMFER, NORMAL, SMALL, EXTRA = 'chamfered-washer', 'grade-c-washer', 'small-washer', 'extra-large-washer'
LARGE = 'large-grade-c-washer'
# Nominal screw size -> bore, outside diameter and thickness (millimeters).
FAMILIES = {
    CHAMFER: ('Chamfered washer', 'ISO 7090', 'Normal', 'A', {
        6: (6.4, 12, 1.6), 5: (5.3, 10, 1), 8: (8.4, 16, 1.6), 10: (10.5, 20, 2),
        12: (13, 24, 2.5), 14: (15, 28, 2.5), 16: (17, 30, 3), 18: (19, 34, 3), 20: (21, 37, 3),
    }),
    NORMAL: ('Grade C flat washer', 'ISO 7091', 'Normal', 'C', {
        6: (6.6, 12, 1.6), 3: (3.4, 7, .5), 4: (4.5, 9, .8), 5: (5.5, 10, 1),
        8: (9, 16, 1.6), 10: (11, 20, 2), 12: (13.5, 24, 2.5), 14: (15.5, 28, 2.5),
        16: (17.5, 30, 3), 18: (20, 34, 3), 20: (22, 37, 3),
    }),
    SMALL: ('Small washer', 'ISO 7092', 'Small', 'A', {
        6: (6.4, 11, 1.6), 3: (3.2, 6, .5), 4: (4.3, 8, .5), 5: (5.3, 9, 1),
        8: (8.4, 15, 1.6), 10: (10.5, 18, 1.6), 12: (13, 20, 2), 14: (15, 24, 2.5),
        16: (17, 28, 2.5), 18: (19, 30, 2.5), 20: (21, 34, 3),
    }),
    LARGE: ('Large grade C washer', 'ISO 7093-2', 'Large', 'C', {
        6: (6.6, 18, 1.6), 3: (3.4, 9, .8), 3.5: (3.9, 11, .8), 4: (4.5, 12, 1), 5: (5.5, 15, 1),
        8: (9, 24, 2), 10: (11, 30, 2.5), 12: (13.5, 37, 3), 14: (15.5, 44, 3), 16: (17.5, 50, 3),
        18: (20, 56, 4), 20: (22, 60, 4), 22: (24, 66, 5), 24: (26, 72, 5), 27: (30, 85, 6),
        30: (33, 92, 6), 33: (36, 105, 6), 36: (39, 110, 8),
    }),
    EXTRA: ('Extra-large washer', 'ISO 7094', 'Extra large', 'C', {
        6: (6.6, 22, 2), 5: (5.5, 18, 2), 8: (9, 28, 3), 10: (11, 34, 3),
        12: (13.5, 44, 4), 14: (15.5, 50, 4), 16: (17.5, 56, 5), 18: (20, 60, 5), 20: (22, 72, 6),
    }),
}
COMMENTS = {
    'Bore': 'Clearance hole diameter. Use Config Table to switch screw sizes.',
    'Outer': 'Full outside diameter. Keep larger than Bore.',
    'Height': 'Thickness measured from the lower bearing face.',
    'Chamfer': 'Leg of the 45 degree bevel at the upper outside edge. Each preset uses 40% of Height.',
}


def dimensions(kind, d):
    bore, outer, height = FAMILIES[kind][-1][d]
    values = dict(Bore=bore, Outer=outer, Height=height)
    if kind == CHAMFER:
        values['Chamfer'] = .4 * height
    return values


def template(folder, kind):
    name, standard, _, _, sizes = FAMILIES[kind]
    params = dimensions(kind, 6)
    commands = [command('parameters.add', name=k, expression=mm(v), favorite=True,
                        comment=COMMENTS[k]) for k, v in params.items()]
    section = [['Bore/2', 0], ['Outer/2', 0]]
    if kind == CHAMFER:
        section += [['Outer/2', 'Chamfer - Height'], ['Outer/2 - Chamfer', '-Height']]
    else:
        section += [['Outer/2', '-Height']]
    section.append(['Bore/2', '-Height'])
    commands += [
        *profile('Washer section', section),
        command('solid.revolve', name='Revolve washer', axis='Z', body_name=name),
        command('material.assign', bodies=[name], material='Steel'),
        command('appearance.assign', bodies=[name], color='#bac5d0',
                pbr=dict(metallic=.94, roughness=.31, dielectric_ior=1.5)),
        command('config.configure', params=list(params)),
        command('config.row', name='Default', rename='M6'),
    ]
    for d in sizes:
        if d != 6:
            commands.append(command('config.row', name=f'M{d}',
                                    values={k: mm(v) for k, v in dimensions(kind, d).items()}))
    return build(folder, f'{standard} {name}', dict(commands=commands))


def check_shape(measure, p):
    body, = measure['bodies']
    assert body['closed'] and body['kernel']['shells'] == 1
    radius, inner, height = p['Outer']/2, p['Bore']/2, p['Height']
    box = body['bbox']
    assert dist(box['min'], [-radius, -radius, 0]) < .001
    assert dist(box['max'], [radius, radius, height]) < .001
    # Remove the volume swept by the single triangular bevel around its centroid.
    c = p.get('Chamfer', 0)
    volume = pi * ((radius**2 - inner**2) * height - c**2 * (radius - c/3))
    assert isclose(body['volume_mm3'], volume, rel_tol=1e-5), (body['volume_mm3'], volume)


def verify(path, kind, d):
    steps = [command('config.table'), command('inspect.measure')]
    sizes = FAMILIES[kind][-1]
    if d == 6:
        steps += [
            command('config.activate', row='M20', refuse_failures=True),
            command('inspect.measure'),
            command('parameters.change', changes={'Bore': '22.5 mm', 'Height': '4.5 mm'}),
            command('inspect.measure'),
        ]
    table, measure, *changes = run(steps, '--in', path)
    assert table['matches'] and table['active'] == f'M{d}' and len(table['rows']) == len(sizes)
    check_shape(measure, dimensions(kind, d))
    if d == 6:
        activation, switched, edits, edited = changes
        assert activation['matches'] and not edits['errors']
        target = dimensions(kind, 20)
        check_shape(switched, target)
        check_shape(edited, dict(target, Bore=22.5, Height=4.5))


def generate(kind):
    name, standard, series, grade, sizes = FAMILIES[kind]
    folder = ROOT / kind
    item = folder / 'item.yml'
    header = item.read_text().partition('\nvariants:')[0].rstrip()
    assert f'name: {name}\n' in header and f'standard: {standard}\n' in header
    lines = [header, 'variants:']
    with TemporaryDirectory() as tmp:
        base = template(Path(tmp), kind)
        for d, (bore, outer, height) in sizes.items():
            size_id = f'm{d}'.replace('.', 'p')
            path = folder / ('model.sc' if d == 6 else f'variants/{size_id}.sc')
            write_size(base, path, d)
            verify(path, kind, d)
            specs = {'Bore': mm(bore), 'Outside diameter': mm(outer), 'Thickness': mm(height),
                     'Series': series, 'Product grade': grade, 'Material': 'Steel'}
            if kind == CHAMFER:
                specs['Outer chamfer'] = mm(dimensions(kind, d)['Chamfer']) + ' × 45°'
            seat = {'Screw size': f'M{d}', 'Radial clearance': mm((bore-d)/2), 'Stack height': mm(height)}
            lines.extend([f'  - id: {size_id}', f'    options: {{Screw size: M{d}}}',
                          '    specs: ' + json.dumps(specs, ensure_ascii=False),
                          '    seat: ' + json.dumps(seat)])
    item.write_text('\n'.join(lines) + '\n')
    print(f'Checked {standard} · {len(sizes)} sizes, table switch and custom dimensions.', flush=True)


if __name__ == '__main__':
    for slug in sys.argv[1:] or FAMILIES:
        generate(slug)

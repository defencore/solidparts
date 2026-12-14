"""Rebuild metric bearing layouts and check their editable geometry with SolidCraft.

Run python3 tools/cad/bearings.py [slug ...] from the repository root.
Thrust rolling bearings use the shared bearing series configuration tables.
"""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from motion import BRONZE, CLI, ROOT, Part, compact_model, run, validate_size
from thrust_series import BALL, NEEDLE, rebuild as rebuild_thrust


def plain(bore, od, width):
    p = Part(Bore=bore, Outside=od, Width=width, EdgeBreak='(Outside - Bore) * 0.025')
    name = 'Bronze bearing'
    p.cylinder(name + ' blank', 'Outside', 'Width', body_name=name)
    p.bore('Width', targets=[name])
    p.chamfer(name + ' rim breaks', [(d, z) for d in (bore, od) for z in (0, width)])
    p.finish(name, BRONZE)
    return p, name


# Nominal shaft, OD/housing, axial width (mm).
FAMILIES = {
    'bronze-sleeve-bearing': [
        (8, 12, 12), (8, 12, 20),
        (10, 14, 10), (10, 14, 16), (12, 16, 20)],
    'bronze-thrust-washer': [
        (8, 16, 1.5), (6, 12, 1.5), (10, 18, 1.5),
        (12, 24, 2), (15, 30, 2)],
}


def generate(part, owner, title, path, bore, od, width):
    part.add('inspect.measure')
    part.add('model.faces', body=owner)
    with TemporaryDirectory() as tmp:
        raw, compact = Path(tmp)/(title + '.sc'), Path(tmp)/'compact.sc'
        measure, faces = run(part.steps, '--save', raw)[-2:]
        validate_size(measure, od, width, 1)
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        for d in (bore, od):
            assert any(abs(2*c['radius'] - d) < .001 and math.hypot(*c['origin'][:2]) < .001
                       and abs(c['axis'][2]) > .999 for c in cylinders), (title, d)
        compact_model(raw, compact)
        edit = ['--param', f'Width={width+.1:g} mm']
        result = json.loads(subprocess.check_output([CLI, 'eval', compact, *edit]))
        assert all(not f['error'] and not f['warning'] for f in result['timeline']), result['timeline']
        validate_size(result, od, width+.1, 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(compact, path)
        print('Checked', title, flush=True)


def rebuild(slug):
    if slug in (BALL, NEEDLE):
        return rebuild_thrust(slug)
    folder = ROOT / 'bearings' / slug
    yml = folder / 'item.yml'
    header = yml.read_text().split('\nvariants:\n')[0].strip()
    lines = [header, 'variants:']
    for i, (bore, od, width) in enumerate(FAMILIES[slug]):
        sleeve = slug == 'bronze-sleeve-bearing'
        key = f'd{bore}-{width}' if sleeve else f'd{bore}'
        title = slug.replace('-', ' ').capitalize() + f' {bore} x {od} x {width:g} mm'
        path = folder / ('model.sc' if i == 0 else f'variants/{key}.sc')
        generate(*plain(bore, od, width), title, path, bore, od, width)
        options = {'Shaft diameter': f'{bore} mm'}
        specs = {'Outside diameter': f'{od} mm', 'Material': '841 bearing bronze'}
        if sleeve:
            options['Length'] = f'{width} mm'
        else:
            specs['Thickness'] = f'{width} mm'
        specs['Lubrication'] = 'Embedded synthetic oil'
        seat = {'Housing bore': f'{od} mm'} if sleeve else {'Axial space': f'{width} mm'}
        lines.append(f'  - id: {key}')
        for field, values in [('options', options), ('specs', specs), ('seat', seat)]:
            lines.append(f'    {field}:')
            lines.extend(f'      {k}: {v}' for k, v in values.items())
    yml.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slugs', nargs='*')
    args = parser.parse_args()
    families = (*FAMILIES, BALL, NEEDLE)
    for slug in args.slugs or families:
        if slug not in families:
            parser.error(f'Unknown bearing family {slug}')
        rebuild(slug)

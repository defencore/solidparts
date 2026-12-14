"""Rebuild metric bearing layouts and check their editable geometry with SolidCraft.

Run python3 tools/cad/bearings.py [slug ...] from the repository root.
The size tables in each README specify nominal external dimensions.
"""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from motion import BRONZE, CHROME, CLI, ROOT, STEEL, Part, compact_model, run, validate_size


def ring(p, name, bore, od, low, high, height, z=0, inner='Bore', outer='Outside'):
    p.cylinder(name + ' blank', outer, height, z, body_name=name)
    p.cylinder(name + ' bore', inner, 'Width + 2 mm', -1, 'cut', targets=[name])
    p.chamfer(name + ' rim breaks', [(d, level) for d in (bore, od) for level in (low, high)])


def plain(bore, od, width, count):
    p = Part(Bore=bore, Outside=od, Width=width, EdgeBreak='(Outside - Bore) * 0.025')
    ring(p, 'Bronze bearing', bore, od, 0, width, 'Width')
    p.finish('Bronze bearing', BRONZE)
    return p, 'Bronze bearing', 1


def roll_pattern(p, name, count):
    p.add('solid.pattern.circular', name=name + ' array', bodies=[name + ' 1'], axis='Z',
          count=count, body_name_template=name + ' {i}', body_name_start=2)
    p.finish([f'{name} {i}' for i in range(1, count+1)], CHROME, .17)


def ball(bore, od, width, count):
    # Dimensions of internal rolling elements are representative. The races
    # remain separate bodies with clearance around the grooved contact path.
    p = Part(Bore=bore, Outside=od, Width=width, Pitch='(Bore + Outside) / 2',
             BallDia='(Outside - Bore) * 0.29', Race='(Width - BallDia * 0.8) / 2',
             CageWidth='BallDia * 0.40', EdgeBreak='BallDia * 0.055')
    diameter = (od-bore)*.29
    race = (width-diameter*.8)/2
    ring(p, 'Lower race', bore, od, 0, race, 'Race')
    ring(p, 'Upper race', bore, od, width-race, width, 'Race', 'Width - Race')
    p.add('solid.torus', name='Raceways', operation='cut', major='Pitch/2',
          minor='BallDia * 0.51', center=[0, 0, 'Width/2'])
    p.finish(['Lower race', 'Upper race'], STEEL)
    ring(p, 'Cage', bore+.5, od-.5, width/2-diameter*.2, width/2+diameter*.2,
         'CageWidth', '(Width - CageWidth)/2', 'Bore + 0.5 mm', 'Outside - 0.5 mm')
    center = ['Pitch/2', 0, 'Width/2']
    p.add('solid.sphere', name='Ball seat', operation='cut', center=center,
          diameter='BallDia * 1.035', targets=['Cage'])
    p.add('solid.pattern.circular', name='Seats', features=['Ball seat'], axis='Z', count=count)
    p.finish('Cage', BRONZE)
    p.add('solid.sphere', name='Rolling ball', operation='new', center=center,
          diameter='BallDia', body_name='Ball 1')
    roll_pattern(p, 'Ball', count)
    return p, 'Lower race', count + 3


def needle(bore, od, width, count):
    p = Part(Bore=bore, Outside=od, Width=width, EdgeBreak='Width * 0.045',
             RollerStart='Bore/2 + 1.1 mm', RollerLength='(Outside - Bore)/2 - 2.2 mm',
             CageWidth='Width * 0.61', Clearance='Width * 0.035')
    ring(p, 'Cage', bore, od, width*.195, width*.805, 'CageWidth', '(Width - CageWidth)/2')
    p.add('solid.box', name='Roller window', operation='cut', length='RollerLength + 2 * Clearance',
          width='Width + 2 * Clearance', height='Width',
          corner=['RollerStart - Clearance', '-Width/2 - Clearance', 0])
    p.add('solid.pattern.circular', name='Windows', features=['Roller window'], axis='Z', count=count)
    p.finish('Cage', '#677384')
    p.add('solid.cylinder', name='Rolling needle', diameter='Width', axis='X', height='RollerLength',
          base=['RollerStart', 0, 'Width/2'], body_name='Roller 1')
    p.add('solid.chamfer', name='Roller end relief', distance='EdgeBreak',
          edges=[[x, width/2, width/2] for x in [bore/2+1.1, od/2-1.1]])
    roll_pattern(p, 'Roller', count)
    return p, 'Cage', count + 1


# Nominal shaft, OD/housing, axial width (mm), illustrative rolling element count.
FAMILIES = {
    'bronze-sleeve-bearing': (plain, [
        (8, 12, 12, 0), (8, 12, 20, 0),
        (10, 14, 10, 0), (10, 14, 16, 0), (12, 16, 20, 0)]),
    'bronze-thrust-washer': (plain, [
        (8, 16, 1.5, 0), (6, 12, 1.5, 0), (10, 18, 1.5, 0),
        (12, 24, 2, 0), (15, 30, 2, 0)]),
    'thrust-ball-bearing': (ball, [
        (8, 16, 5, 12), (5, 12, 4, 10), (6, 14, 5, 10),
        (7, 17, 6, 10), (9, 20, 7, 11)]),
    'needle-thrust-bearing': (needle, [
        (15, 28, 2, 18), (10, 24, 2, 14), (12, 26, 2, 16),
        (17, 30, 2, 20), (20, 35, 2, 24)]),
}


def generate(part, owner, expected, title, path, bore, od, width):
    part.add('inspect.interference')
    part.add('inspect.measure')
    part.add('model.faces', body=owner)
    with TemporaryDirectory() as tmp:
        raw, compact = Path(tmp)/(title + '.sc'), Path(tmp)/'compact.sc'
        measure, faces = run(part.steps, '--save', raw)[-2:]
        validate_size(measure, od, width, expected)
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        for d in (bore, od):
            assert any(abs(2*c['radius'] - d) < .001 and math.hypot(*c['origin'][:2]) < .001
                       and abs(c['axis'][2]) > .999 for c in cylinders), (title, d)
        compact_model(raw, compact)
        edit = ['--param', f'Width={width+.1:g} mm']
        result = json.loads(subprocess.check_output([CLI, 'eval', compact, *edit]))
        assert all(not f['error'] and not f['warning'] for f in result['timeline']), result['timeline']
        validate_size(result, od, width+.1, expected)
        if expected > 1:
            run([{'command': 'inspect.interference'}], '--in', compact, *edit)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(compact, path)
        print('Checked', title, flush=True)


def rebuild(slug):
    folder = ROOT / 'bearings' / slug
    yml = folder / 'item.yml'
    header = yml.read_text().split('\nvariants:\n')[0].strip()
    lines = [header, 'variants:']
    build, sizes = FAMILIES[slug]
    for i, (bore, od, width, count) in enumerate(sizes):
        sleeve = slug == 'bronze-sleeve-bearing'
        key = f'd{bore}-{width}' if sleeve else f'd{bore}'
        title = slug.replace('-', ' ').capitalize() + f' {bore} x {od} x {width:g} mm'
        path = folder / ('model.sc' if i == 0 else f'variants/{key}.sc')
        generate(*build(bore, od, width, count), title, path, bore, od, width)
        options = {'Shaft diameter': f'{bore} mm'}
        specs = {'Outside diameter': f'{od} mm', 'Material': '841 bearing bronze' if build is plain else 'Steel'}
        if sleeve:
            options['Length'] = f'{width} mm'
        else:
            specs['Thickness'] = f'{width} mm'
        if build is plain:
            specs['Lubrication'] = 'Embedded synthetic oil'
        else:
            specs['Cage'] = 'Bronze' if build is ball else 'Steel'
            specs['Thrust washers'] = 'Two included' if build is ball else 'Not included'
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
    for slug in args.slugs or FAMILIES:
        if slug not in FAMILIES:
            parser.error(f'Unknown bearing family {slug}')
        rebuild(slug)

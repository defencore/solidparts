"""Generate open flat, V-section and synchronous belt drives with exact tangencies."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run


FLAT = 'flat-belt-drive'
VEE = 'v-belt-drive'
TIMING = 'timing-belt-drive'
BELT = '#313b49'
TOOTH_COUNT = 56
PATH = ['a1', 'l1', 'a2', 'l2', 'a3']


def mm(value):
    return f'{value:g} mm'


def length(small, large, center):
    """Exact open pitch-loop length with two unequal wrap angles."""
    diff = large - small
    return (2*math.sqrt(center*center - diff*diff) + math.pi*(small + large)
            + 2*diff*math.asin(diff/center))


def spacing(small, large, target):
    """Choose shaft spacing so a whole number of pitches exactly closes the loop."""
    low, high = small + large, target / 2
    assert length(small, large, low) < target < length(small, large, high)
    for _ in range(64):
        mid = (low + high) / 2
        if length(small, large, mid) < target:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def belt_path(p, vee):
    # Start at the leftmost point. Arc endpoints and the two common external
    # tangents share sketch vertices, so resizing the pulleys preserves tangency.
    p.add('sketch.create', plane='XY', name='Belt path')
    p.add('sketch.arc.center_point', center='origin', start=['-Rin', 0],
          end=['-Rin * SinAlpha', '-Rin * CosAlpha'])
    p.add('sketch.line', points=['a1.end', ['CenterDistance - Rout * SinAlpha', '-Rout * CosAlpha']], infer=False)
    p.add('sketch.arc.center_point', center=['CenterDistance', 0], start='l1.end',
          end=['CenterDistance - Rout * SinAlpha', 'Rout * CosAlpha'])
    p.add('sketch.line', points=['a2.end', ['-Rin * SinAlpha', 'Rin * CosAlpha']], infer=False)
    p.add('sketch.arc.center_point', center='origin', start='l2.end', end='a1.start')
    p.add('sketch.solve')
    p.add('sketch.finish')
    inside = 'BeltWidth/2 - Thickness * tan(20 deg)' if vee else 'BeltWidth/2'
    p.add('sketch.create', plane='XZ', name='Belt section')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['-Rin - OuterDepth', '-BeltWidth/2'], ['-Rin - OuterDepth', 'BeltWidth/2'],
        ['-Rin + InnerDepth', inside], ['-Rin + InnerDepth', f'-({inside})']])
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.sweep', sketch='Belt section', path_sketch='Belt path', path=PATH,
          operation='new', body_name='Belt', name='Continuous belt')
    p.add('browser.visibility', items=['Belt path', 'Belt section'], visible=False)


def pulley(p, name, radius, bore, kind, teeth=None):
    """Turn a hub, rim, bore and running surface in a single axial section."""
    p.add('component.create', name=name, grounded=False)
    hub = f'{bore}/2 + HubWall'
    rim = f'{radius} - InnerDepth - AirGap'
    if kind == VEE:
        top, root = f'{radius} + OuterDepth - 1 mm', f'{radius} - InnerDepth - 1 mm'
        opening = 'BeltWidth/2 - 1 mm * tan(20 deg) + AirGap'
        bottom = 'BeltWidth/2 - (Thickness + 1 mm) * tan(20 deg) + AirGap'
        track = [(top, 'HalfFace - Break'), (top, opening), (root, bottom)]
        rim = top
    elif kind == TIMING:
        rim = f'{radius} + OuterDepth + 0.3 mm'
        track = [(rim, 'HalfFace - Break'), (rim, 'BeltWidth/2 + AirGap'),
                 (f'{radius} - InnerDepth - AirGap', 'BeltWidth/2 + AirGap')]
    else:
        track = [(rim, 'HalfFace - Break')]
    edges = [(f'{rim} - Break', 'HalfFace'), *track]
    outline = [
        (f'{bore}/2 + Break', 'HalfFace'),
        *edges,
        *((r, f'-({z})') for r, z in reversed(edges)),
        (hub, '-HalfFace'),
        (hub, '-HalfFace - HubHeight + Break'),
        (f'{hub} - Break', '-HalfFace - HubHeight'),
        (f'{bore}/2 + Break', '-HalfFace - HubHeight'),
        (f'{bore}/2', '-HalfFace - HubHeight + Break'),
        (f'{bore}/2', 'HalfFace - Break'),
    ]
    p.add('sketch.create', plane='XZ', name=f'{name} section')
    p.add('sketch.line', closed=True, infer=False, points=outline)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name=f'Turn {name.lower()}', axis='Z', operation='new', body_name=name)
    if teeth:
        pockets(p, name, radius, teeth)
    # Six holes rotate with the web and act as motion witnesses in the viewer.
    clearance = f'{radius} - InnerDepth - 2 mm' if not teeth else f'{radius} - Pitch * 0.53'
    p.add('solid.cylinder', name=f'{name} window', operation='cut', targets=[name],
          diameter=f'({clearance} - ({hub})) * 0.55',
          base=[f'({clearance} + {hub})/2', 0, '-HalfFace - 1 mm'], height='2*HalfFace + 2 mm')
    p.add('solid.pattern.circular', name=f'{name} web', features=[f'{name} window'], axis='Z', count=6)
    p.finish(name, '#b68a56' if name == 'Driver' else STEEL)
    p.add('component.activate', component='root')


def axis(occurrence):
    return dict(occurrence=occurrence, point=[0, 0, 0], z=[0, 0, 1], x=[1, 0, 0])


def assembly(p, synchronous=False):
    p.add('joint.as_built', type='revolute', name='Input', a='root', b='Driver:1')
    p.add('joint.create', type='revolute', name='Output', a=axis('root'), b=axis('Driven:1'),
          flip=True, offset_x='CenterDistance')
    p.add('joint.gear', a='Input', b='Output', ra='Rin', rb='Rout', internal=True)
    if not synchronous:
        p.add('motion.study', name='Pulley rotation', steps=72,
              keys=[dict(joint='Input', points=[[0, 0], [72, 360]])])
    p.add('inspect.interference')


def design(kind, size, ratio, width, center, tooth_count=TOOTH_COUNT):
    vee = kind == VEE
    timing = kind == TIMING
    if timing:
        p = Part(Pitch=size, BeltWidth=width, InputBore=8, OutputBore=10)
        p.add('parameters.add', name='InputDiameter', expression='16 * Pitch / pi')
        p.add('parameters.add', name='CenterDistance', expression=f'{center / size:.14f} * Pitch')
    else:
        p = Part(InputDiameter=size, CenterDistance=center, BeltWidth=width,
                 Thickness=6 if vee else 2.4, InputBore=12, OutputBore=16)
    p.add('parameters.add', name='Ratio', expression=str(ratio), unit='', favorite=not timing)
    if timing:
        p.add('parameters.add', name='Thickness', expression='0.28 * Pitch')
    for key, expr in dict(Rin='InputDiameter/2', Rout='Rin * Ratio', Break='0.35 mm',
                          AirGap='0.04 mm', HubWall='3 mm', HubHeight='4 mm',
                          HalfFace='BeltWidth/2 + 2 mm',
                          OuterDepth='Thickness/3' if vee else 'Thickness/2',
                          InnerDepth='Thickness - OuterDepth').items():
        p.add('parameters.add', name=key, expression=expr)
    for key, expr in dict(SinAlpha='(Rout - Rin)/CenterDistance',
                          CosAlpha='sqrt(1 - SinAlpha * SinAlpha)').items():
        p.add('parameters.add', name=key, expression=expr, unit='')
    p.add('parameters.add', name='PitchLength', expression=(
        '2*CenterDistance*CosAlpha + pi*(Rin+Rout) + 2*(Rout-Rin)*(asin(SinAlpha)/1 rad)'))
    belt_path(p, vee)
    elastomer = ['Belt']
    if timing:
        belt_teeth(p, tooth_count)
        elastomer += [f'Tooth {index+1}' for index in range(tooth_count)]
    p.add('material.create', name='Belt elastomer', density_g_cm3=1.2, color=BELT)
    p.add('material.assign', bodies=elastomer, material='Belt elastomer')
    p.add('appearance.assign', bodies=elastomer, color=BELT, pbr=dict(metallic=0, roughness=.75, dielectric_ior=1.5))
    pulley(p, 'Driver', 'Rin', 'InputBore', kind, 16 if timing else None)
    pulley(p, 'Driven', 'Rout', 'OutputBore', kind, int(16*ratio) if timing else None)
    assembly(p, timing)
    return p


def pockets(p, name, radius, teeth):
    # Nominal trapezoidal timing section with flank relief for entry and exit.
    p.add('sketch.create', name=f'{name} groove', plane='XY', offset='-BeltWidth/2')
    p.add('sketch.line', closed=True, infer=False, points=[
        [f'{radius}', '-Pitch * 0.34'], [f'{radius}', 'Pitch * 0.34'],
        [f'{radius} - 0.45 * Pitch', 'Pitch * 0.16'], [f'{radius} - 0.45 * Pitch', '-Pitch * 0.16']])
    p.add('sketch.finish')
    p.add('solid.extrude', name=f'{name} tooth space', distance='BeltWidth', operation='cut', targets=[name])
    p.add('solid.pattern.circular', name=f'{name} teeth', count=teeth,
          features=[f'{name} tooth space'], axis='Z')


def belt_teeth(p, tooth_count):
    p.add('sketch.create', name='Timing tooth profile', plane='XY', offset='-BeltWidth/2')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['-Rin + 0.16*Pitch', '-Pitch * 0.2'], ['-Rin + 0.16*Pitch', 'Pitch * 0.2'],
        ['-Rin + 0.39*Pitch', 'Pitch * 0.1'], ['-Rin + 0.39*Pitch', '-Pitch * 0.1']])
    p.add('sketch.finish')
    p.add('solid.extrude', name='Timing tooth', distance='BeltWidth', operation='new', body_name='Tooth 1')
    p.add('solid.pattern.path', name='Teeth around pitch line', path_sketch='Belt path', path=PATH,
          bodies=['Tooth 1'], orientation='path', count=tooth_count, spacing='Pitch',
          body_name_start=2, body_name_template='Tooth {i}')


def close(actual, expected, tol=.001):
    assert abs(actual - expected) < tol, (actual, expected)


def verify_teeth(bodies, r1, r2, center, pitch, tooth_count=TOOTH_COUNT):
    """Check the centroid of every trapezoid against its analytic pitch station."""
    close(length(r1, r2, center), tooth_count*pitch)
    # Tooth depth is 0.23 pitch and the outer edge is twice the width of the tip.
    offset = pitch * (.16 + .23*4/9)
    alpha = math.asin((r2-r1)/center)
    arc = r1*(math.pi/2-alpha)
    tangent = center*math.cos(alpha)
    for index in range(tooth_count):
        # The return span and both upper arcs mirror the lower half of the path.
        station = min(index, tooth_count-index)*pitch
        if station <= arc:
            angle = math.pi + station/r1
            x, y = (r1-offset)*math.cos(angle), (r1-offset)*math.sin(angle)
        elif station <= arc+tangent:
            x = (station-arc)*math.cos(alpha) - (r1-offset)*math.sin(alpha)
            y = -(station-arc)*math.sin(alpha) - (r1-offset)*math.cos(alpha)
        else:
            angle = (station-arc-tangent)/r2 - math.pi/2 - alpha
            x, y = center + (r2-offset)*math.cos(angle), (r2-offset)*math.sin(angle)
        target = (x, y if index <= tooth_count//2 else -y, 0)
        close(math.dist(bodies[f'Tooth {index+1}']['center_of_mass'], target), 0)


def verify(model, kind, size, ratio, width, center, edit, tooth_count=TOOTH_COUNT):
    timing = kind == TIMING
    dim = {}
    if edit:
        width += 1
        dim.update(BeltWidth=width)
        if timing:
            center *= (size + 0.25) / size
            size += 0.25
            dim.update(Pitch=size, InputBore=8.5, OutputBore=10.5)
        else:
            center += 6
            ratio += .1
            size += 1
            dim.update(InputDiameter=size, Ratio=ratio, InputBore=13,
                       OutputBore=17, CenterDistance=center)
    args = [arg for k, val in dim.items() for arg in ('--param', f'{k}={val:g}')]
    summary = json.loads(subprocess.check_output([CLI, 'eval', model, *args]))
    assert all(not (row['error'] or row['warning']) for row in summary['timeline'])
    assert all(s['dof'] == 0 and s['profiles'] == 1 for s in summary['sketches'])
    bodies = {b['name']: b for b in summary['bodies']}
    assert len(bodies) == 3 + (tooth_count if timing else 0)
    assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies.values())
    r1 = size*16/math.tau if timing else size/2
    r2 = r1*ratio
    outer = size*.14 if timing else 2 if kind == VEE else 1.2
    limits = [-r1-outer, -r2-outer, -width/2, center+r2+outer, r2+outer, width/2]
    bbox = bodies['Belt']['bbox']
    for a, b in zip(bbox['min'] + bbox['max'], limits, strict=True):
        close(a, b)
    pulley_checks = Part()
    for name in ('Driver', 'Driven'):
        pulley_checks.add('model.faces', body=name)
    pulley_checks.add('joint.list')
    pulley_checks.add('inspect.interference')
    # The static tooth pattern is cyclic after an advance of one complete pitch.
    turn = 360 / 16 if timing else 72
    pulley_checks.add('joint.drive', joint='Input', value=turn)
    pulley_checks.add('inspect.interference')
    pulley_checks.add('joint.list')
    results = run(pulley_checks.steps, '--in', model, *args)
    close(results[2]['links'][0]['ratio'], 1/ratio)
    output = next(j for j in results[-1]['joints'] if j['name'] == 'Output')
    close(output['values'][0]['value'], turn / ratio)
    bores = (dim.get('InputBore', 8 if timing else 12), dim.get('OutputBore', 10 if timing else 16))
    for result, bore, x in zip(results[:2], bores, [0, center], strict=True):
        cylinders = [f['cylinder'] for f in result['faces'] if 'cylinder' in f]
        assert any(abs(c['radius']*2 - bore) < .001 and math.hypot(c['origin'][0]-x, c['origin'][1]) < .001
                   for c in cylinders)
    if timing:
        verify_teeth(bodies, r1, r2, center, size, tooth_count)


def sizes(kind):
    for d in ((5, 8) if kind == TIMING else (50, 64)):
        for ratio in (1.5, 2):
            if kind == TIMING:
                r1 = 16*d/math.tau
                for width in (12, 16):
                    yield d, ratio, width, spacing(r1, r1*ratio, TOOTH_COUNT*d)
            else:
                for center in (125, 165):
                    for width in ((12, 18) if kind == FLAT else (10, 13)):
                        yield d, ratio, width, center


def record(kind, size, ratio, width, center, tooth_count=TOOTH_COUNT):
    timing = kind == TIMING
    r1 = 16*size/math.tau if timing else size/2
    r2 = r1*ratio
    pitch_length = length(r1, r2, center)
    wrap_angle = 180 - 2*math.degrees(math.asin((r2-r1)/center))
    key = (('p' if timing else 'd') + f'{size}-r{ratio:g}-w{width}').replace('.', 'p')
    options = {'Pitch' if timing else 'Input diameter': mm(size), 'Ratio': f'{ratio:g}:1'}
    specs = {}
    if timing:
        specs.update({'Input teeth': 16, 'Output teeth': int(16*ratio), 'Belt teeth': tooth_count,
                      'Input diameter': f'{2*r1:.4f} mm', 'Center distance': f'{center:.8f} mm'})
    else:
        key += f'-c{center}'
        options['Center distance'] = mm(center)
    options['Belt width'] = mm(width)
    if kind == VEE:
        specs.update({'Groove angle': '40°', 'Belt height': '6 mm'})
    if kind == FLAT:
        specs['Belt thickness'] = '2.4 mm'
    specs.update({'Output diameter': mm(2*r2), 'Belt pitch length': f'{pitch_length:.3f} mm',
                  'Input wrap': f'{wrap_angle:.2f}°', 'Output rotation': 'Same as input',
                  'Material': 'Steel and elastomer'})
    seat = {'Input bore': '8 mm' if timing else '12 mm', 'Output bore': '10 mm' if timing else '16 mm',
            'Pulley face width': mm(width + 4), 'Hub extension': '4 mm'}
    return key, {'options': options, 'specs': specs, 'seat': seat}


def generate(kind):
    folder = ROOT/'belt-drives'/kind
    item = folder/'item.yml'
    lines = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for i, values in enumerate(sizes(kind)):
        key, data = record(kind, *values)
        path = folder/('model.sc' if i == 0 else f'variants/{key}.sc')
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)/(kind.replace('-', ' ').capitalize() + ' ' + key + '.sc')
            compact = Path(tmp)/'compact.sc'
            p = design(kind, *values)
            run(p.steps, '--save', raw)
            compact_model(raw, compact)
            for edited in (False, True):
                verify(compact, kind, *values, edited)
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(compact, path)
        print(f'Checked {kind}/{key}', flush=True)
        lines.append(f'  - id: {key}')
        for group, fields in data.items():
            lines.append(f'    {group}:')
            lines.extend(f'      {key}: "{value}"' for key, value in fields.items())
    item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=[FLAT, VEE, TIMING])
    args = parser.parse_args()
    for family in [args.item] if args.item else [FLAT, VEE, TIMING]:
        generate(family)

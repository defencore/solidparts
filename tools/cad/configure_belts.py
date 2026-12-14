"""Add native SolidCraft configurations after belt_drives.py or motion.py."""
import argparse
import hashlib
import io
import json
import math
import zipfile

from belt_drives import (FLAT, TIMING, TOOTH_COUNT, VEE, close, sizes, spacing,
                         verify_teeth)
from motion import PARTS, ROOT, Part, run

PULLEY = 'timing-pulley'
FAMILIES = (FLAT, VEE, TIMING, PULLEY)
# Opposite belt stations and both outermost pulley grooves must line up.
# A 56-tooth loop clears the flanges for even driven counts up to 48 teeth.
RATIOS = tuple(z / 16 for z in range(16, 49, 2))


def timing(params, features):
    """Drive tooth count and shaft spacing from the same reduction."""
    features['Driven teeth']['pattern']['count'] = '16 * Ratio'

    def length(name, expression):
        params[name] = dict(name=name, expr=expression, unit='mm', model=False)

    # Newton's method for the exact open-belt length. The derivative with
    # respect to spacing is 2 cos(alpha). Three iterations close the loop
    # for every supported ratio, including equal pulleys.
    length('FreeSpan', f'{TOOTH_COUNT} * Pitch - pi * (Rin + Rout)')
    length('DeltaR', 'Rout - Rin')
    length('SpanA', 'FreeSpan/2')
    for start, end in [('SpanA', 'SpanB'), ('SpanB', 'SpanC'), ('SpanC', 'CenterDistance')]:
        sine = f'DeltaR/{start}'
        length(end, f'(FreeSpan - 2 * DeltaR * (asin({sine}) / 1 rad)) / '
                    f'(2 * sqrt(1 - ({sine}) * ({sine})))')
    params['Ratio']['comment'] = 'Enter 1 to 3 in steps of 0.125. The driver has 16 teeth.'
    params['CenterDistance']['comment'] = 'Calculated to close the 56-tooth loop. Adjust Pitch and Ratio.'
    return dict(id='ratios', name='Use even driven tooth counts from 16 to 48',
                enabled=True, enforce_on_edit=True, length_unit='mm',
                condition=dict(type='always'),
                effect=dict(type='allow_parameter_values', parameter='Ratio',
                            expressions=[f'{r:g}' for r in RATIOS]))


def choices(kind):
    if kind == PULLEY:
        for z, bore, width in PARTS['belt-drives/timing-pulley'][2].values():
            yield f'{z}T · {bore} mm bore', dict(Teeth=z, Bore=bore, Pitch=3, BeltWidth=width,
                                                  HubDiameter=14, HubHeight=7)
    elif kind == TIMING:
        for pitch in (5, 8):
            for ratio in RATIOS:
                for width in (12, 16):
                    name = f'{pitch} mm pitch · {ratio:g}:1 · {width} mm wide'
                    yield name, dict(Pitch=pitch, Ratio=ratio, BeltWidth=width,
                                     InputBore=8, OutputBore=10)
    else:
        for diameter, ratio, width, center in sizes(kind):
            name = f'Ø{diameter} · {ratio:g}:1 · {center} mm centers · {width} mm wide'
            yield name, dict(InputDiameter=diameter, Ratio=ratio, CenterDistance=center,
                             BeltWidth=width, Thickness=6 if kind == VEE else 2.4,
                             InputBore=12, OutputBore=16)


def configure(doc, kind):
    assert doc['format'] == 'solidcraft/90'
    params = {p['name']: p for p in doc['params']}
    features = {f['name']: f for f in doc['features']}
    if kind == PULLEY:
        pattern = features['Belt pockets']['pattern']
        if 'Teeth' not in params:
            params['Teeth'] = dict(name='Teeth', expr=pattern['count'], unit='', model=False)
        params['Teeth']['comment'] = 'Whole tooth count. Sets the pitch diameter and pocket pattern.'
        pattern['count'] = 'Teeth'
        params['DrumOD']['expr'] = 'Pitch * Teeth / pi - 0.72 mm'
    else:
        params['InputBore']['comment'] = 'Driver shaft diameter in mm.'
        params['OutputBore']['comment'] = 'Driven shaft diameter in mm.'
        params['Ratio']['comment'] = 'Driven pitch diameter divided by driver pitch diameter.'
        params['CenterDistance']['comment'] = 'Shaft spacing in mm. Leave clearance between pulley rims.'
    rule = timing(params, features) if kind == TIMING else None
    doc['params'] = list(params.values())

    # Rebuilding a configured file must preserve the row IDs.
    if 'configs' in doc:
        doc['next_id'] = min(row['id'] for row in doc['configs']['rows'])
    columns = list(next(choices(kind))[1])
    doc['favorites'] = columns
    current = [params[key]['expr'] for key in columns]
    rows, identities = [], {}
    active = None
    for name, values in choices(kind):
        cells = [f'{values[key]:g}' for key in columns]
        if current == cells:
            active = name
        index = doc['next_id']
        key = hashlib.sha256(f'{doc["name"]}/{name}'.encode()).digest()[:6]
        identities[str(index)] = int.from_bytes(key, 'big')
        rows.append(dict(id=index, name=name, cells=cells))
        doc['next_id'] += 1
    assert active
    doc['configs'] = dict(active=active, columns=[dict(param=k) for k in columns],
                          rows=rows, row_identities=identities)
    if rule:
        doc['configs']['rules'] = [rule]


def configured(path, kind):
    with zipfile.ZipFile(path) as source:
        doc = json.loads(source.read('document.json'))
        configure(doc, kind)
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as target:
            for name in source.namelist():
                data = (json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()
                        if name == 'document.json' else source.read(name))
                target.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
        return output.getvalue()


def verify_timing(path):
    """Check alternate rows, hand-edited ratios and one pitch of pulley motion."""
    for ratio in RATIOS:
        pitch = 5 if ratio <= 2 else 8
        steps = Part()
        steps.add('config.activate', row=f'{pitch} mm pitch · 1.5:1 · 16 mm wide')
        steps.add('parameters.change', name='Ratio', expression=f'{ratio:g}')
        steps.add('inspect.interference')
        steps.add('inspect.measure')
        steps.add('joint.drive', joint='Input', value=22.5)
        steps.add('inspect.interference')
        steps.add('joint.list')
        results = run(steps.steps, '--in', path)
        bodies = {b['name']: b for b in results[3]['bodies']}
        assert len(bodies) == 3 + TOOTH_COUNT
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies.values())
        r1 = 16 * pitch / math.tau
        r2 = r1 * ratio
        center = spacing(r1, r2, TOOTH_COUNT * pitch)
        verify_teeth(bodies, r1, r2, center, pitch)
        output = next(j for j in results[-1]['joints'] if j['name'] == 'Output')
        close(output['values'][0]['value'], 22.5 / ratio)
        print(f'Checked {ratio:g}:1 at {pitch} mm pitch', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    parser.add_argument('--verify-timing', action='store_true')
    args = parser.parse_args()
    for family in [args.item] if args.item else FAMILIES:
        folder = ROOT / 'belt-drives' / family
        for model in sorted(folder.rglob('*.sc')):
            data = configured(model, family)
            if model.read_bytes() != data:
                model.write_bytes(data)
        print(f'Configured {family}', flush=True)
        if family == TIMING and args.verify_timing:
            verify_timing(folder / 'model.sc')

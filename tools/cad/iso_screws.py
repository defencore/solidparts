"""Build four ISO screw families, their matching cutters and editable size tables."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile
from collections.abc import Callable
from dataclasses import dataclass

from thread_controls import install, settings
from screws import CLI, CUTTER, DEFAULT, ROOT, THREADS, Script, mm, model_path

CHEESE, PAN, FLAT, COLLAR = 'slotted-cheese-head', 'slotted-pan-head', 'slotted-countersunk', 'flanged-button-head'
LABELS = {
    CHEESE: ('ISO 1207', 'Slotted cheese head screw', 'Cheese'),
    PAN: ('ISO 1580', 'Slotted pan head screw', 'Pan'),
    FLAT: ('ISO 2009', 'Slotted countersunk screw', 'Slotted flat'),
    COLLAR: ('ISO 7380-2', 'Button head screw with collar', 'Collar'),
}
# Head diameter, head height, modeled drive width and depth in mm.
# For a slotted head the width lies inside the slot tolerance band.
# For the socket the drive width denotes the nominal hex key.
HEADS = {
    CHEESE: {3: (5.5, 2, .93, .85), 4: (7, 2.6, 1.38, 1.1),
             5: (8.5, 3.3, 1.38, 1.3), 6: (10, 3.9, 1.78, 1.6)},
    PAN: {3: (5.6, 1.8, .93, .7), 4: (8, 2.4, 1.38, 1),
          5: (9.5, 3, 1.38, 1.2), 6: (12, 3.6, 1.78, 1.4)},
    FLAT: {3: (5.5, 1.65, .93, .72), 4: (8.4, 2.7, 1.38, 1.15),
           5: (9.3, 2.7, 1.38, 1.25), 6: (11.3, 3.3, 1.78, 1.4)},
    COLLAR: {3: (5.2, 1.65, 2, 1.04), 4: (7.2, 2.2, 2.5, 1.30),
             5: (8.8, 2.75, 3, 1.56), 6: (10, 3.3, 4, 2.08)},
}
# ISO 7380-2 diameter, thickness and neck radius.
COLLARS = {3: (6.9, .7, .3), 4: (9.4, .8, .4), 5: (11.8, 1, .45), 6: (13.6, 1.2, .5)}
LENGTHS = {3: (6, 8, 10, 12, 16, 20), 4: (6, 8, 10, 12, 16, 20),
           5: (8, 10, 12, 16, 20), 6: (10, 12, 16, 20, 25)}
SIZES = [DEFAULT] + [(d, size) for d, lengths in LENGTHS.items() for size in lengths if (d, size) != DEFAULT]


def screw_values(style, d, length):
    width, height, drive, depth = HEADS[style][d]
    values = dict(Nominal=mm(d), Length=mm(length), HeadDiameter=mm(width), HeadHeight=mm(height))
    if style == COLLAR:
        diameter, thickness, neck = COLLARS[d]
        values.update(KeySize=mm(drive), KeyDepth=mm(depth), CollarDiameter=mm(diameter),
                      CollarHeight=mm(thickness), NeckRadius=mm(neck))
    else:
        values.update(SlotWidth=mm(drive), SlotDepth=mm(depth))
    # Threads end where the straight shank runs into the head or neck fillet.
    end = 'HeadHeight' if style == FLAT else 'NeckRadius' if style == COLLAR else 'Nominal * 0.05'
    values['ThreadLength'] = f'Length - {end}'
    return values


def seat_values(style, d):
    _, clearance, bore, _ = THREADS[d]
    height = HEADS[style][d][1]
    values = dict(Clearance=mm(clearance))
    if style == FLAT:
        values.update(SinkDiameter=mm(d + 2 * height))
    elif style == CHEESE:
        values.update(BoreDiameter=mm(bore), BoreDepth=mm(height + .4))
    elif style == COLLAR:
        values.update(EntryDiameter=mm(d + 2 * COLLARS[d][2] + .2))
    return values


def dimensions(style, d):
    width, height, drive, depth = HEADS[style][d]
    seat = seat_values(style, d)
    specs = {'Pitch': mm(THREADS[d][0]), 'Head height': mm(height), 'Head diameter': mm(width),
             'Material': 'Steel'}
    mounting = {'Clearance hole': seat['Clearance']}
    if style == COLLAR:
        diameter, thickness, _ = COLLARS[d]
        specs.update({'Hex key': mm(drive), 'Socket depth': mm(depth),
                      'Collar diameter': mm(diameter), 'Collar thickness': mm(thickness)})
        mounting.update({'Neck relief diameter': seat['EntryDiameter'], 'Neck relief angle': '90°'})
    else:
        specs.update({'Slot width': mm(drive), 'Slot depth': mm(depth)})
    if style == CHEESE:
        mounting.update({'Counterbore diameter': seat['BoreDiameter'], 'Counterbore depth': seat['BoreDepth']})
    elif style == FLAT:
        specs['Length datum'] = 'Top of head'
        mounting.update({'Countersink diameter': seat['SinkDiameter'], 'Countersink angle': '90°'})
    return specs, mounting


def design(style, d=6, length=20, thread_length=None):
    body = LABELS[style][1]
    script = Script()
    add, param = script.add, script.parameter
    descriptions = dict(
        Nominal='Use Config Table to switch all dimensions to another metric thread.',
        Length='Overall length including the head.' if style == FLAT else 'Length from bearing surface to tip.',
        ThreadLength='Length from the tip. Keep the formula for a full thread or enter a shorter value in mm.',
        HeadHeight='Height including the collar.' if style == COLLAR else 'Head height.',
        HeadDiameter='Diameter above the collar.' if style == COLLAR else 'Actual head diameter.',
        KeySize='Nominal hex key size.', KeyDepth='Hexagon recess depth.',
        SlotWidth='Width across the slot.', SlotDepth='Depth from the top face.',
        CollarHeight='Axial thickness of the integral collar.', CollarDiameter='Diameter across the collar.',
        NeckRadius='Radius where the shank meets the collar.')
    values = screw_values(style, d, length)
    if thread_length is not None:
        values['ThreadLength'] = thread_length
    for key, value in values.items():
        param(key, value, descriptions[key])
    if style == FLAT:
        param('Rim', 'HeadHeight - (HeadDiameter - Nominal) / 2', 'Cylindrical land above the cone.')
        add('solid.cone', name='90 degree head', body_name=body, diameter='Nominal',
            top_diameter='HeadDiameter', base=[0, 0, '-HeadHeight'], height='HeadHeight - Rim')
        add('solid.cylinder', name='Head rim', operation='join', diameter='HeadDiameter',
            base=[0, 0, '-Rim'], height='Rim')
    elif style == COLLAR:
        param('Crown', '1.3 * KeySize', 'Diameter of the top flat.')
        param('Rise', 'HeadHeight - CollarHeight', 'Height above the collar.')
        param('CenterZ', 'HeadHeight - Rise/2 - (HeadDiameter^2 - Crown^2)/(8*Rise)', 'Dome center.')
        add('solid.cylinder', name='Head blank', body_name=body, diameter='HeadDiameter',
            base=[0, 0, 'CollarHeight'], height='Rise')
        add('solid.sphere', name='Spherical crown', operation='intersect', center=[0, 0, 'CenterZ'],
            radius='sqrt((Crown/2)^2 + (HeadHeight - CenterZ)^2)')
        add('solid.cylinder', name='Integral collar', diameter='CollarDiameter', height='CollarHeight',
            operation='join')
        diameter, thickness, _ = COLLARS[d]
        add('solid.fillet', name='Collar edge', edges=[[diameter / 2, 0, thickness]], radius='CollarHeight / 4')
    else:
        width, height = HEADS[style][d][:2]
        add('solid.cylinder', name='Head', body_name=body, diameter='HeadDiameter', height='HeadHeight')
        add('solid.fillet', name='Crown radius', edges=[[width/2, 0, height]],
            radius='HeadHeight / 2' if style == PAN else 'HeadHeight / 12')
    add('solid.cylinder', name='Shank', operation='join', diameter='Nominal', base=[0, 0, '-Length'],
        height='Length - HeadHeight' if style == FLAT else 'Length')
    if style != FLAT:
        add('solid.fillet', name='Neck radius', edges=[[d / 2, 0, 0]],
            radius='NeckRadius' if style == COLLAR else 'Nominal * 0.05')
    if style == COLLAR:
        add('sketch.create', name='Drive profile', plane='XY', offset='HeadHeight')
        add('sketch.line', closed=True, points=[
            [f'KeySize * ({i}) / (2 * sqrt(3))', f'KeySize * ({j}) / 2']
            for i, j in [(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)]])
        add('sketch.solve')
        add('sketch.finish')
        add('solid.extrude', name='Hex socket', distance='-KeyDepth', operation='cut')
        add('solid.cone', name='Socket entry', operation='cut', base=[0, 0, 'HeadHeight'],
            radius='KeySize * 0.59', top_radius='KeySize * 0.49', height='-KeySize * 0.1')
    else:
        bottom = '-SlotDepth' if style == FLAT else 'HeadHeight - SlotDepth'
        add('solid.box', name='Driver slot', operation='cut', length='2 * HeadDiameter', width='SlotWidth',
            height='SlotDepth + 1 mm', corner=['-HeadDiameter', '-SlotWidth / 2', bottom])
    add('solid.thread', name='Metric coarse thread', face=[d / 2, 0, -length * .8],
        length='ThreadLength', modeled=True, tip='start', ease_out='short')
    add('material.assign', bodies=[body], material='Steel')
    return script


def add_tool(script, style, kit, d=6, through=40, *, screw_body=None):
    add, param = script.add, script.parameter
    for key, value in seat_values(style, d).items():
        param(key, value, 'Tool dimension for the selected screw size.')
    param('ThroughDepth', 'Length' if kit else through, 'Depth below the screw datum.')
    cone = 'SinkDiameter' if style == FLAT else 'EntryDiameter' if style == COLLAR else None
    if cone:
        param('SinkDepth', f'({cone} - Clearance) / 2', 'Depth of 90° cone to clearance diameter.')
    add('solid.cylinder', name='Clearance tool', body_name=CUTTER, diameter='Clearance',
        base=[0, 0, '-ThroughDepth'], height='ThroughDepth - SinkDepth' if cone else 'ThroughDepth')
    if cone:
        add('solid.cone', name='Countersink' if style == FLAT else 'Neck relief', operation='join',
            targets=[CUTTER], base=[0, 0, '-SinkDepth'], diameter='Clearance', top_diameter=cone, height='SinkDepth')
    if style == CHEESE:
        add('solid.cylinder', name='Counterbore', operation='join', targets=[CUTTER],
            diameter='BoreDiameter', height='BoreDepth')
    add('appearance.assign', bodies=[CUTTER], color='#0AA5C9', opacity=.35)
    if kit:
        add('inspect.interference', exclude_pairs=[[screw_body or LABELS[style][1], CUTTER, 'The tool encloses the screw.']])
        add('browser.visibility', visible=False, items=[CUTTER])


DESCRIPTIONS = {
    CHEESE: (
        'A cylindrical steel head with a straight slot and a slight radius around the top edge.',
        'Use in covers and machine housings with room for a flat blade.',
        'The shoulder supports the head inside a counterbore. The seat tool recesses the head 0.4 mm below the surface.',
        ['slotted', 'flat blade', 'cheese head', 'cylindrical', 'прямий шліц', 'гвинт з циліндричною головкою']),
    PAN: (
        'A wide slotted head with a rounded outer edge and a flat bearing surface.',
        'Use on brackets and panels that can accommodate a projecting screw head.',
        'The head rests on the top surface of the panel. The tool forms the clearance hole for the shank.',
        ['slotted', 'flat blade', 'pan head', 'прямий шліц', 'гвинт з напівкруглою головкою']),
    FLAT: (
        'A slotted screw with a 90° countersunk head. The overall length includes the head.',
        'Use in panels that need a flush outer face and access with a flat blade.',
        'The seat tool extends the bearing cone to the flush face. Its theoretical diameter exceeds the actual head diameter.',
        ['slotted', 'flat head', 'countersink', 'flush', 'потайний гвинт', 'прямий шліц', 'потайна головка']),
    COLLAR: (
        'A low button head with a hex socket and an integral circular collar.',
        'Use for a wider bearing surface where a separate washer would be hard to handle.',
        'The tool forms a small entry bevel to clear the radius under the collar. Check the reduced loadability of this head style before use.',
        ['Allen', 'hex socket', 'button flange', 'flanged', 'collar', 'гвинт з фланцем', 'гвинт з буртиком', 'шестигранник']),
}


@dataclass(frozen=True)
class ScrewSeries:
    """Head-specific data and geometry for families using the same M3–M6 presets."""
    labels: dict
    descriptions: dict
    screw_values: Callable
    seat_values: Callable
    dimensions: Callable
    design: Callable
    add_tool: Callable


STANDARD = ScrewSeries(LABELS, DESCRIPTIONS, screw_values, seat_values, dimensions, design, add_tool)


def template(style, mode, folder, *, series=STANDARD):
    script = Script() if mode == 'seat' else series.design(style)
    if mode != 'model':
        series.add_tool(script, style, mode == 'kit')
    path = folder / f'{style}-{mode}.sc'
    result = subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path],
                            input=script.to_json(), text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError(f'{path.name} failed: {result.stderr[:700]}')
    with zipfile.ZipFile(path) as z:
        return {name: z.read(name) for name in z.namelist() if not name.startswith('cache/')}


def export(template_files, style, d, length, mode, path, *, series=STANDARD):
    """Select a native row before writing, retaining the same feature topology."""
    doc = json.loads(template_files['document.json'])
    params = {p['name']: p for p in doc['params']}
    standard = series.labels[style][0]
    if mode == 'seat':
        values = series.seat_values(style, d)
        doc['name'] = f'{standard} M{d} seat tool'
        doc['favorites'] = ['ThroughDepth', 'Clearance']
    else:
        def config(d, length):
            values = series.screw_values(style, d, length)
            values.update(settings(length))
            if mode == 'kit':
                values.update(series.seat_values(style, d))
            return values

        values = config(d, length)
        active = f'{standard} M{d} × {length}'
        doc['name'] = active + (' with seat tool' if mode == 'kit' else '')
        doc['favorites'] = ['Length', 'ThreadLength']
        rows, identifiers = [], {}
        for i, (nominal, size) in enumerate(SIZES, doc['next_id']):
            label = f'{standard} M{nominal} × {size}'
            dims = config(nominal, size)
            rows.append(dict(id=i, name=label, cells=[dims[key] for key in values]))
            key = hashlib.sha256(f'{style}/{mode}/{label}'.encode()).digest()[:6]
            identifiers[str(i)] = int.from_bytes(key, 'big')
        doc['configs'] = dict(active=active, columns=[dict(param=key) for key in values],
                              rows=rows, row_identities=identifiers)
        doc['next_id'] += len(rows)
    for key, expr in values.items():
        if key != 'FullThread':
            params[key]['expr'] = expr
    if mode != 'seat':
        install(doc, series.screw_values(style, d, length)['ThreadLength'])
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'w') as z:
        for name, data in template_files.items():
            if name == 'document.json':
                data = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
            z.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)


def verify(report, style, d, length, mode='model', through=40):
    """Check the actual rebuilt B-rep, including the separate hidden tool if present."""
    bodies = {b['name']: b for b in report['bodies']}
    assert len(bodies) == (2 if mode == 'kit' else 1)
    assert not any(step.get('error') or step.get('warning') for step in report.get('timeline', []))

    def check_body(name, x, y, bottom, top):
        body = bodies[name]
        actual = body['bbox']['min'] + body['bbox']['max']
        expected = [-x, -y, bottom, x, y, top]
        assert body['closed'] and body['volume_mm3'] > 0
        assert all(abs(a-b) < .01 for a, b in zip(actual, expected)), (actual, expected)

    width, height, drive, _ = HEADS[style][d]
    if mode != 'seat':
        radius = (COLLARS[d][0] if style == COLLAR else width) / 2
        # The slot in the flat screw breaks both opposite points of the maximum diameter.
        x = (radius**2 - (drive/2)**2)**.5 if style == FLAT else radius
        check_body(LABELS[style][1], x, radius, -length, 0 if style == FLAT else height)
    if mode != 'model':
        tool = seat_values(style, d)
        diameter = max(float(value.split()[0]) for key, value in tool.items() if key != 'BoreDepth')
        check_body(CUTTER, diameter / 2, diameter / 2, -through if mode == 'seat' else -length,
                   float(tool.get('BoreDepth', '0').split()[0]))


def metadata(style, *, series=STANDARD):
    standard, body, label = series.labels[style]
    description, application, principle, keywords = series.descriptions[style]
    header = dict(name=body, standard=standard, source='Purchased', family='screw', head=label,
                  description=description, application=application, principle=principle, keywords=keywords)
    text = ''.join(f'{k}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in header.items())
    text += 'variants:\n'
    for d, length in SIZES:
        specs, seat = series.dimensions(style, d)
        key = f'm{d}-{length}'
        text += (f'  - id: {key}\n'
                 f'    options: {{Thread: M{d}, Length: {mm(length)}}}\n'
                 f'    specs: {json.dumps(specs)}\n'
                 f'    seat: {json.dumps(seat, ensure_ascii=False)}\n'
                 f'    seatModel: seats/m{d}.sc\n'
                 f'    kitModel: kits/{key}.sc\n')
    folder = ROOT / style
    (folder / 'item.yml').write_text(text)


def verify_switch(style, *, series=STANDARD):
    """Switch a kit across nominal threads, resize, then exercise the actual seat cut."""
    script = Script()
    add = script.add
    add('config.activate', row=f'{series.labels[style][0]} M3 × 6', refuse_failures=True)
    add('config.table')
    add('model.threads')
    add('parameters.change', changes={'Length': '12.5 mm', 'FullThread': '0', 'ThreadLength': '6.25 mm'})
    add('model.threads')
    add('browser.visibility', visible=True, items=[CUTTER])
    add('solid.box', length=20, width=20, height=8 + (2.4 if style == CHEESE else 0),
        corner=[-10, -10, -8], body_name='Plate', name='Test stock')
    add('solid.combine', target='Plate', tools=[CUTTER], operation='cut', name='Form seat')
    add('inspect.interference')
    kit = ROOT / style / 'kits/m6-20.sc'
    results = json.loads(subprocess.check_output([CLI, 'run', '-', '--in', kit, '--results', '--param-check', 'strict'],
                                                 input=script.to_json(), text=True, timeout=120))
    assert results[1]['matches'] and results[2]['threads'][0]['designation'] == 'M3'
    thread = results[4]['threads'][0]
    assert abs(thread['end'] - thread['start'] - 6.25) < .001
    assert results[-2]['changed_bodies'] == ['Plate']
    fit = results[-1]
    assert fit['checked'] == 2 and not any(fit[key] for key in ('count', 'unchecked', 'pairs_not_checked',
                                                               'budget_exceeded', 'truncated')), fit


def generate(style, *, series=STANDARD):
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ('model', 'kit', 'seat'):
            files = template(style, mode, Path(tmp), series=series)
            pairs = [(d, None) for d in LENGTHS] if mode == 'seat' else SIZES
            for d, length in pairs:
                if mode == 'model':
                    path = model_path(style, d, length)
                elif mode == 'kit':
                    path = ROOT / style / f'kits/m{d}-{length}.sc'
                else:
                    path = ROOT / style / f'seats/m{d}.sc'
                export(files, style, d, length, mode, path, series=series)
    metadata(style, series=series)


def main(series=STANDARD, check=verify, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('styles', nargs='*')
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    styles = args.styles or list(series.labels)
    if not set(styles) <= series.labels.keys():
        parser.error(f'Available families: {", ".join(series.labels)}')
    if not args.check_only:
        for style in styles:
            generate(style, series=series)
            print(f'Built {style}', flush=True)
    for style in styles:
        verify_switch(style, series=series)
        print(f'Checked configuration switch and mounting cut for {style}', flush=True)
    for style in styles:
        for d, lengths in LENGTHS.items():
            for mode, length, path in [
                ('model', lengths[0], model_path(style, d, lengths[0])),
                ('kit', lengths[-1], ROOT / style / f'kits/m{d}-{lengths[-1]}.sc'),
                ('seat', None, ROOT / style / f'seats/m{d}.sc')
            ]:
                check(json.loads(subprocess.check_output([CLI, 'eval', path])), style, d, length, mode)
        print(f'Checked {style} at all diameters', flush=True)


if __name__ == '__main__':
    main()

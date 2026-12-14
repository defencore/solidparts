"""Regenerate the native SolidCraft screw families and their catalog records."""
import argparse
import io
import json
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2] / 'catalog/fastening/screws'
CLI = os.getenv('SOLIDCRAFT_CLI') or shutil.which('solidcraft-cli') or '/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli'
CAP, BUTTON, FLAT, HEX = 'socket-head-cap', 'button-head', 'countersunk', 'hex-head'
DEFAULT = (6, 20)
CUTTER = 'CUT TOOL - Mounting seat'
LENGTHS = {
    3: [6, 8, 10, 12, 16, 20, 25],
    4: [6, 8, 10, 12, 16, 20, 25, 30],
    5: [8, 10, 12, 16, 20, 25, 30, 35],
    6: [10, 12, 16, 20, 25, 30, 35, 40],
    8: [12, 16, 20, 25, 30, 35, 40, 45],
    10: [16, 20, 25, 30, 35, 40, 45, 50]
}
# Nominal thread, pitch, normal clearance diameter, socket cap bore diameter and depth.
THREADS = {
    3: (0.5, 3.4, 6.5, 3.4), 4: (0.7, 4.5, 8, 4.4), 5: (0.8, 5.5, 10, 5.4),
    6: (1, 6.6, 11, 6.4), 8: (1.25, 9, 15, 8.6), 10: (1.5, 11, 18, 10.6)
}
# Nominal head diameter (or width across flats), height, drive width, socket depth.
HEADS = {
    CAP: {
        3: (5.5, 3, 2.5, 1.3), 4: (7, 4, 3, 2), 5: (8.5, 5, 4, 2.5),
        6: (10, 6, 5, 3), 8: (13, 8, 6, 4), 10: (16, 10, 8, 5),
    },
    BUTTON: {
        3: (5.7, 1.65, 2, 1.04), 4: (7.6, 2.2, 2.5, 1.3), 5: (9.5, 2.75, 3, 1.56),
        6: (10.5, 3.3, 4, 2.08), 8: (14, 4.4, 5, 2.6), 10: (17.5, 5.5, 6, 3.12),
    },
    FLAT: {
        3: (5.81, 1.86, 2, 1.1), 4: (7.96, 2.48, 2.5, 1.5), 5: (10, 3.1, 3, 1.9),
        6: (12, 3.72, 4, 2.2), 8: (16, 4.96, 5, 3), 10: (20, 6.2, 6, 3.6),
    },
    HEX: {
        3: (5.5, 2, 0, 0), 4: (7, 2.8, 0, 0), 5: (8, 3.5, 0, 0),
        6: (10, 4, 0, 0), 8: (13, 5.3, 0, 0), 10: (16, 6.4, 0, 0),
    },
}
CROWNS = {3: 2.6, 4: 3.8, 5: 5, 6: 6, 8: 7.7, 10: 10}
LABELS = {
    CAP: ('Socket head cap screw', 'ISO 4762'),
    BUTTON: ('Button head screw', 'ISO 7380-1'),
    FLAT: ('Countersunk screw', 'ISO 10642'),
    HEX: ('Hex head bolt', 'ISO 4017')
}


class Script:
    def __init__(self):
        self.commands = []

    def add(self, command, **params):
        self.commands.append(dict(command=command, params=params))

    def parameter(self, name, value, comment):
        expr = value if isinstance(value, str) else f'{value:g} mm'
        self.add('parameters.add', name=name, expression=expr, comment=comment)

    def to_json(self):
        return json.dumps({'commands': self.commands})


def design(style, d, length, *, head=None, thread_length=None):
    width, height, drive, depth = head or HEADS[style][d]
    body = LABELS[style][0]
    script = Script()
    add, parameter = script.add, script.parameter

    def hexagon(profile, across, offset, distance, **params):
        # Each point follows the user parameter, giving a fully constrained sketch.
        add('sketch.create', name=profile, plane='XY', offset=offset)
        add('sketch.line', closed=True, points=[
            [f'{across} * ({i}) / (2 * sqrt(3))', f'{across} * ({j}) / 2']
            for i, j in [(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)]
        ])
        add('sketch.solve')
        add('sketch.finish')
        add('solid.extrude', distance=distance, **params)

    parameter('Nominal', d, 'ISO coarse major diameter. Match the remaining dimensions when changing sizes.')
    parameter('Length', length, 'Overall length' if style == FLAT else 'Under-head length')
    parameter('AcrossFlats' if style == HEX else 'HeadDiameter', width, 'Head width')
    parameter('HeadHeight', height, 'Axial head height')
    if thread_length is not None:
        parameter('ThreadLength', thread_length, 'Thread extent measured from the tip towards the head')
    if style != HEX:
        parameter('KeySize', drive, 'Hexagon width across flats')
        parameter('KeyDepth', depth, 'Hexagon recess depth')
    if style == HEX:
        parameter('Collar', 'HeadHeight * 0.06', 'Thickness of the circular bearing land')
        add('solid.cylinder', name='Bearing face', body_name=body, diameter='AcrossFlats * 0.96', height='Collar')
        hexagon('Wrench profile', 'AcrossFlats', 'Collar', 'HeadHeight - Collar', name='Hexagonal boss', operation='join')
        add('solid.cone', name='Turned bevel', operation='intersect',
            radius='AcrossFlats * 0.47 + HeadHeight * sqrt(3)',
            top_radius='AcrossFlats * 0.47', height='HeadHeight')
    elif style == FLAT:
        parameter('Rim', 'HeadHeight - (HeadDiameter - Nominal) / 2', 'Cylindrical land above the cone')
        add('solid.cone', name='90 degree seat', body_name=body, diameter='Nominal',
            top_diameter='HeadDiameter', base=[0, 0, '-HeadHeight'], height='HeadHeight - Rim')
        add('solid.cylinder', name='Head rim', operation='join', diameter='HeadDiameter', base=[0, 0, '-Rim'], height='Rim')
    else:
        add('solid.cylinder', name='Head', body_name=body, diameter='HeadDiameter', height='HeadHeight')
        if style == CAP:
            add('solid.chamfer', name='Rim bevel', distance='HeadDiameter * 0.045', edges=[[width / 2, 0, height]])
        else:
            parameter('Crown', CROWNS[d], 'Diameter of the top flat')
            # Sphere through the edge of the top flat and the end of the rim.
            parameter('Rise', 'HeadHeight * 0.85', 'Height above the cylindrical rim')
            parameter('CenterZ', 'HeadHeight - Rise/2 - (HeadDiameter^2 - Crown^2)/(8*Rise)', 'Dome center')
            add('solid.sphere', name='Spherical crown', operation='intersect', center=[0, 0, 'CenterZ'],
                radius='sqrt((Crown/2)^2 + (HeadHeight - CenterZ)^2)')
    add('solid.cylinder', name='Shank', diameter='Nominal', operation='join', base=[0, 0, '-Length'],
        height='Length - HeadHeight' if style == FLAT else 'Length')
    if style != FLAT:
        add('solid.fillet', name='Neck radius', radius='Nominal * 0.04', edges=[[d / 2, 0, 0]])
    if style != HEX:
        top = '0 mm' if style == FLAT else 'HeadHeight'
        hexagon('Drive profile', 'KeySize', top, '-KeyDepth', operation='cut', name='Hex socket')
        add('solid.cone', name='Socket entry', operation='cut', base=[0, 0, top],
            radius='KeySize * 0.59', top_radius='KeySize * 0.49', height='-KeySize * 0.10')
    # Let SolidCraft derive the metric coarse designation from the cylindrical face.
    extent = {} if style == HEX else {'length': '2 * Nominal + 12 mm'}
    if thread_length is not None:
        extent = {'length': 'ThreadLength'}
    add('solid.thread', name='Metric coarse thread', face=[d / 2, 0, -length * 0.8], modeled=True,
        tip='start', ease_out='short', **extent)
    add('material.assign', bodies=[body], material='Steel')
    return script.to_json()


def check(style, d, length, report, *, head=None):
    width, height, _, _ = head or HEADS[style][d]
    # The hexagonal stock has opposite corners on X and flats on Y.
    x = width / math.sqrt(3) if style == HEX else width / 2
    expected = [-x, -width / 2, -length, x, width / 2, 0 if style == FLAT else height]
    body, = report['bodies']
    actual = body['bbox']['min'] + body['bbox']['max']
    if any(abs(a - b) > 0.01 for a, b in zip(actual, expected)):
        raise ValueError(f'Expected {expected}, got {actual}')
    if not body['closed'] or body['material'] != 'Steel' or body['face_types'].get('other', 0) < 2:
        raise ValueError(f'Expected a closed steel fastener with helical faces: {body}')
    if 'timeline' in report:
        if any(s['dof'] or s['status'] != 'solved' for s in report['sketches']):
            raise ValueError(f"Unconstrained sketch: {report['sketches']}")
        if not any(f['type'] == 'ThreadFeature' for f in report['timeline']):
            raise ValueError('Missing thread')
        for f in report['timeline']:
            if f['error'] or f['warning']:
                raise ValueError(f'Feature issue: {f}')


def save_model(source, output):
    # Suppress regenerable preview and tessellation caches on GitHub Pages.
    contents = io.BytesIO()
    with zipfile.ZipFile(source) as archive, zipfile.ZipFile(contents, 'w') as target:
        for entry in archive.infolist():
            if not entry.filename.startswith('cache/'):
                target.writestr(entry, archive.read(entry))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(contents.getvalue())
    return output


def evaluate(path, style, d, length, *, override=False):
    command = [CLI, 'eval', path]
    if override:
        command.extend(['--param', f'Length={length} mm'])
    check(style, d, length, json.loads(subprocess.check_output(command)))


def model_path(style, d, length):
    return ROOT / style / ('model.sc' if (d, length) == DEFAULT else f'variants/m{d}-{length}.sc')


def generate(data):
    style, d, length = data
    title = f'{LABELS[style][1]} M{d}x{length}'
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / (title + '.sc')
        run = subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path],
                             input=design(style, d, length), capture_output=True, text=True, timeout=120)
        if run.returncode:
            raise RuntimeError(f'{title} failed: {run.stderr}')
        check(style, d, length, json.loads(run.stdout))
        output = save_model(path, model_path(style, d, length))
        if (d, length) == DEFAULT:
            evaluate(output, style, d, length)
            evaluate(output, style, d, 25, override=True)
    print(title, flush=True)

def configurations():
    return [DEFAULT] + [(d, length) for d, lengths in LENGTHS.items()
                        for length in lengths if (d, length) != DEFAULT]


def seat_dimensions(style, d, head):
    # Keep the same recess allowance above a low head. For a flush 90°
    # screw the projected cone reaches the top plane beyond its actual rim.
    _, clearance, bore, depth = THREADS[d]
    height = (head or HEADS[style][d])[1]
    if style == FLAT:
        return clearance, d + 2 * height, 0
    if style == CAP:
        return clearance, bore, depth - d + height
    return clearance, clearance, 0


def seat(style, d, *, kit, head=None, through=40):
    # Tool and screw share their origin. The host part is the only subtraction target.
    script = Script()
    add, parameter = script.add, script.parameter
    clearance, bore, depth = seat_dimensions(style, d, head)
    parameter('Clearance', clearance, 'Clearance hole diameter')
    parameter('ThroughDepth', 'Length' if kit else through, 'Distance from the datum to the lower end of the tool')
    if style == FLAT:
        parameter('SinkDiameter', bore, 'Theoretical diameter at the flush face')
        parameter('SinkDepth', '(SinkDiameter - Clearance) / 2', 'Depth to clearance diameter at 90 degrees')
    add('solid.cylinder', name='Clearance tool', body_name=CUTTER, diameter='Clearance',
        base=[0, 0, '-ThroughDepth'], height='ThroughDepth - SinkDepth' if style == FLAT else 'ThroughDepth')
    if style == FLAT:
        add('solid.cone', name='Countersink tool', operation='join', targets=[CUTTER], base=[0, 0, '-SinkDepth'],
            diameter='Clearance', top_diameter='SinkDiameter', height='SinkDepth')
    if style == CAP:
        parameter('BoreDiameter', bore, 'Counterbore diameter')
        parameter('BoreDepth', depth, 'Distance from the bearing plane to the top of the host')
        add('solid.cylinder', name='Counterbore tool', operation='join', targets=[CUTTER],
            diameter='BoreDiameter', height='BoreDepth')
    add('appearance.assign', bodies=[CUTTER], color='#0AA5C9', opacity=0.35)
    if kit:
        add('inspect.interference', exclude_pairs=[[LABELS[style][0], CUTTER, 'The clearance tool intentionally encloses the screw.']])
        add('browser.visibility', visible=False, items=[CUTTER])
    return script.to_json()


def verify_seat(report, style, d, length=None, *, head=None, through=40):
    _, bore, depth = seat_dimensions(style, d, head)
    radius = bore / 2
    expected = [-radius, -radius, -(length or through), radius, radius, depth]
    cutter, = [b for b in report['bodies'] if b['name'] == CUTTER]
    actual = cutter['bbox']['min'] + cutter['bbox']['max']
    if not cutter['closed'] or any(abs(a - b) > 0.01 for a, b in zip(actual, expected)):
        raise ValueError(f'Invalid seat, expected {expected}, got {actual}')
    if length:
        check(style, d, length, {'bodies': [b for b in report['bodies'] if b['name'] != CUTTER]}, head=head)


def make_seat(data):
    style, d, length = data
    path = ROOT / style / (f'kits/m{d}-{length}.sc' if length else f'seats/m{d}.sc')
    title = f'{LABELS[style][1]} M{d}' + (f'x{length} with seat tool' if length else ' seat tool')
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / (title + '.sc')
        command = [CLI, 'run', '-', '--param-check', 'strict', '--save', file]
        if length:
            command.extend(['--in', model_path(style, d, length)])
        run = subprocess.run(command, input=seat(style, d, kit=bool(length)), text=True,
                             capture_output=True, timeout=120)
        if run.returncode:
            raise RuntimeError(f'{title} failed: {run.stderr}')
        verify_seat(json.loads(run.stdout), style, d, length)
        save_model(file, path)
        if not length or (d, length) == DEFAULT:
            report = json.loads(subprocess.check_output([CLI, 'eval', path]))
            verify_seat(report, style, d, length)
            if any(f['error'] or f['warning'] for f in report['timeline']):
                raise ValueError(f'Invalid seat timeline in {path}')
    print(title, flush=True)


def check_fit(style):
    """Subtract the M6 kit tool from a test plate, then test the actual seated screw."""
    path = ROOT / style / 'kits/m6-20.sc'
    extra = THREADS[6][3] if style == CAP else 0
    script = Script()
    script.add('browser.visibility', visible=True, items=[CUTTER])
    script.add('solid.box', length=30, width=30, height=10 + extra,
               corner=[-15, -15, -10], body_name='Plate', name='Test stock')
    script.add('solid.combine', target='Plate', tools=[CUTTER], operation='cut', name='Form seat')
    script.add('inspect.interference')
    command = [CLI, 'run', '-', '--in', path, '--results', '--param-check', 'strict']
    results = json.loads(subprocess.check_output(command, input=script.to_json(), text=True, timeout=120))
    cut, report = results[-2:]
    if cut['removed_bodies'] != [CUTTER] or cut['changed_bodies'] != ['Plate']:
        raise ValueError(f'Unexpected result of seat cut in {path}: {cut}')
    if (report['count'] or report['checked'] != 2 or report['pairs_not_checked'] or
            report['unchecked'] or report['budget_exceeded'] or report['truncated']):
        raise ValueError(f'Interference check did not pass in {path}: {report}')
    print(f'{style}: M6 seat cut and fit verified')


# Text is kept next to its model in the catalog. The generator owns the variant rows.
def mm(value):
    return f'{value:g} mm'


def dimensions(style, d, *, head=None):
    width, height, drive, depth = head or HEADS[style][d]
    pitch = THREADS[d][0]
    clearance, bore, bore_depth = seat_dimensions(style, d, head)
    specs = {'Pitch': mm(pitch), 'Head height': mm(height), 'Material': 'Steel'}
    seat_info = {'Clearance hole': mm(clearance)}
    if style == HEX:
        specs['Across flats'] = mm(width)
    else:
        specs.update({'Head diameter': mm(width), 'Hex key': mm(drive), 'Socket depth': mm(depth)})
    if style == FLAT:
        seat_info.update({'Countersink diameter': mm(bore), 'Countersink angle': '90°'})
        specs['Length datum'] = 'Top of head'
    if style == CAP:
        seat_info.update({'Counterbore diameter': mm(bore), 'Counterbore depth': mm(bore_depth)})
    return specs, seat_info


def variant(style, d, length):
    specs, seat_info = dimensions(style, d)
    key = f'm{d}-{length}'
    return (f'  - id: {key}\n'
            f'    options: {{Thread: M{d}, Length: {mm(length)}}}\n'
            f'    specs: {json.dumps(specs)}\n'
            f'    seat: {json.dumps(seat_info, ensure_ascii=False)}\n'
            f'    seatModel: seats/m{d}.sc\n'
            f'    kitModel: kits/{key}.sc\n')


def catalog_rows(style):
    path = ROOT / style / 'item.yml'
    header = path.read_text(encoding='utf-8').split('\nvariants:\n')[0]
    rows = ''.join(variant(style, d, length) for d, length in configurations())
    path.write_text(header.rstrip() + '\nvariants:\n' + rows, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2)
    parser.add_argument('--style', choices=list(HEADS), help='Rebuild just one head style')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--metadata-only', action='store_true', help='Refresh generated YAML rows only')
    modes.add_argument('--check-fit', action='store_true', help='Test a seat cut with each existing M6 kit')
    args = parser.parse_args()
    styles = [args.style] if args.style else list(HEADS)
    parts = [(s, d, length) for d, length in configurations() for s in styles]
    if not (args.metadata_only or args.check_fit):
        with ThreadPoolExecutor(args.jobs) as workers:
            list(workers.map(generate, parts))
            list(workers.map(make_seat, [(s, d, None) for d in THREADS for s in styles] + parts))
    for style in styles:
        if not args.metadata_only:
            check_fit(style)
        if not args.check_fit:
            catalog_rows(style)

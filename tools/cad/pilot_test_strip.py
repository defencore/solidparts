"""Generate and verify native pilot-hole test strips and printable binary STL copies."""
from hashlib import sha256
import json
import math
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from hardware import CATALOG, mm, profile
from motion import Part, run


ROOT = CATALOG / 'self-tapping' / 'pilot-test-strip'
SIZES = (2, 2.5, 3, 3.5, 4)
DEFAULT = 3
PILOTS = ((-3, .80), (0, .825), (3, .85))
BODY = 'Pilot test strip'
COLOR = '#438AE5'


def design():
    p = Part()
    for name, value, comment in [
        ('Nominal', DEFAULT, 'Outside diameter measured over the screw threads.'),
        ('Depth', 4*DEFAULT, 'Blind hole depth including the entry chamfer. Leave room below the tip.'),
        ('Floor', 1.6, 'Thickness of the flat base under the holes.'),
        ('HoleOffset', 0, 'Change all three bore diameters by this amount. Keep each smaller than Nominal.'),
    ]:
        p.add('parameters.add', name=name, expression=mm(value), comment=comment, favorite=True)
    p.add('parameters.add', name='Top', expression='Depth + Floor')
    # Clip one corner at the small-pilot end. The base prints flat on Z = 0.
    outline = [(-4.5, -.5), (-3.5, -1.5), (4.5, -1.5), (4.5, 1.5), (-4.5, 1.5)]
    p.steps.extend(profile('Keyed footprint', [
        [f'{x} * Nominal', f'{y} * Nominal'] for x, y in outline
    ], plane='XY'))
    p.add('solid.extrude', name='Base', distance='Floor', body_name=BODY)
    for x, ratio in PILOTS:
        center = [f'{x} * Nominal', 0]
        label = f'{100*ratio:g}%'
        diameter = f'({ratio} * Nominal + HoleOffset)'
        p.add('solid.cylinder', name='Boss ' + label, operation='join', base=[*center, 'Floor'],
              diameter='2.25 * Nominal', height='Depth')
        p.add('solid.cylinder', name='Pilot ' + label, operation='cut', base=[*center, 'Floor'],
              diameter=diameter, height='Depth + 1 mm')
        p.add('solid.cone', name='Entry ' + label, operation='cut', base=[*center, 'Top'],
              diameter='Nominal', top_diameter=diameter, height=f'({diameter} - Nominal) / 2')
    p.add('material.create', name='Test polymer', density_g_cm3=1.24, color=COLOR)
    p.add('material.assign', bodies=[BODY], material='Test polymer')
    p.add('appearance.assign', bodies=[BODY], color=COLOR,
          pbr=dict(metallic=0, roughness=.65, dielectric_ior=1.5))
    p.add('config.configure', params=['Nominal', 'Depth'])
    p.add('config.row', name='Default', rename=mm(DEFAULT))
    for d in SIZES:
        if d != DEFAULT:
            p.add('config.row', name=mm(d), values={'Nominal': mm(d), 'Depth': mm(4*d)})
    return p


def write_native(source, destination):
    # Leave out cache files and stabilize the generated configuration identities.
    with ZipFile(source) as archive:
        doc = json.loads(archive.read('document.json'))
        container = archive.read('container.json')
    table = doc['configs']
    table['row_identities'] = {
        str(r['id']): int.from_bytes(sha256(f"{BODY}/{r['name']}".encode()).digest()[:6], 'big')
        for r in table['rows']
    }
    with ZipFile(destination, 'w') as archive:
        archive.writestr(ZipInfo('document.json'), json.dumps(doc, separators=(',', ':'), sort_keys=True),
                         compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo('container.json'), container, compress_type=ZIP_DEFLATED)


def check_shape(measure, inspection, d, depth, offset=0):
    body, = measure['bodies']
    assert body['closed'] and body['kernel']['shells'] == 1 and body['volume_mm3'] > 0
    top = depth + 1.6
    assert math.dist(body['bbox']['min'], [-4.5*d, -1.5*d, 0]) < .001
    assert math.dist(body['bbox']['max'], [4.5*d, 1.5*d, top]) < .001
    holes = sorted(inspection['holes'], key=lambda hole: hole['center'][0])
    for hole, (x, ratio) in zip(holes, PILOTS, strict=True):
        assert math.dist(hole['center'], [x*d, 0, top]) < .001
        assert not hole['through'] and abs(hole['depth'] - depth) < .001
        assert abs(hole['diameter'] - (ratio*d+offset)) < .001
        assert abs(hole['countersink']['diameter'] - d) < .001
        assert abs(hole['countersink']['angle_deg'] - 90) < .001


def check_print(path):
    # A closed, consistently wound STL has exactly one reverse for each directed edge.
    data = path.read_bytes()
    count, = struct.unpack_from('<I', data, 80)
    assert len(data) == 84 + 50*count and count > 0
    edges = set()
    for tri in struct.iter_unpack('<12fH', data[84:]):
        a, b, c = tri[3:6], tri[6:9], tri[9:12]
        for u, v in [(a, b), (b, c), (c, a)]:
            assert u != v and (u, v) not in edges
            edges.add((u, v))
    assert all((v, u) in edges for u, v in edges)


def main():
    (ROOT / 'variants').mkdir(parents=True, exist_ok=True)
    (ROOT / 'print').mkdir(exist_ok=True)
    with TemporaryDirectory() as folder:
        source = Path(folder) / 'Pilot test strip.sc'
        run(design().steps, '--save', source)
        for d in SIZES:
            key = f'd{d:g}'.replace('.', 'p')
            p = Part()
            p.add('config.activate', row=mm(d), refuse_failures=True)
            raw = Path(folder) / f'Pilot test strip {d:g} mm.sc'
            run(p.steps, '--in', source, '--save', raw)
            path = ROOT / ('model.sc' if d == DEFAULT else f'variants/{key}.sc')
            write_native(raw, path)
            stl = ROOT / 'print' / f'{key}.stl'
            checks = Part()
            checks.add('config.table')
            checks.add('inspect.measure')
            checks.add('inspect.holes')
            table, measure, holes = run(checks.steps, '--in', path, '--chord', '0.01', '--out', stl)
            assert table['matches'] and table['active'] == mm(d) and len(table['rows']) == len(SIZES)
            check_shape(measure, holes, d, 4*d)
            check_print(stl)
            edits = Part()
            edits.add('parameters.change', changes={'Depth': mm(4*d+1), 'HoleOffset': '0.05 mm'})
            edits.add('inspect.measure')
            edits.add('inspect.holes')
            response, changed, holes = run(edits.steps, '--in', path)
            assert not response['errors']
            check_shape(changed, holes, d, 4*d+1, .05)
            print('Checked', path.name, stl.name, flush=True)


if __name__ == '__main__':
    main()

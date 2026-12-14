"""Build UCFL two-bolt bearing units and a matching three-hole mounting tool."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import mm
from motion import ROOT, CHROME, STEEL, Part, run
from special_bearings import polymer
from tapered_rollers import turn

SLUG = 'two-bolt-flange-bearing'
# Metric UCFL 200 cast housings with UC inserts, no grease fitting.
# Unit, d, D, A0, H, L, A1, J, N, A, B, C, A2, nominal mounting bolt size.
ROWS = [
    (204, 20, 47, 33.3, 113, 60, 11, 90, 12, 25.5, 31, 17, 15, 10),
    (201, 12, 47, 33.3, 113, 60, 11, 90, 12, 25.5, 31, 17, 15, 10),
    (202, 15, 47, 33.3, 113, 60, 11, 90, 12, 25.5, 31, 17, 15, 10),
    (203, 17, 47, 33.3, 113, 60, 11, 90, 12, 25.5, 31, 17, 15, 10),
    (205, 25, 52, 35.8, 130, 68, 13, 99, 16, 27, 34.1, 17, 16, 14),
    (206, 30, 62, 40.2, 148, 80, 13, 117, 16, 31, 38.1, 19, 18, 14),
    (207, 35, 72, 44.4, 161, 90, 15, 130, 16, 34, 42.9, 20, 19, 14),
    (208, 40, 80, 51.2, 175, 100, 15, 144, 16, 36, 49.2, 21, 21, 14),
    (209, 45, 85, 52.2, 188, 108, 16, 148, 19, 38, 49.2, 22, 22, 16),
    (210, 50, 90, 54.6, 197, 115, 16, 157, 19, 40, 51.6, 24, 22, 16),
    (211, 55, 100, 58.4, 224, 130, 18, 184, 19, 43, 55.6, 25, 25, 16),
    (212, 60, 110, 68.7, 250, 140, 18, 202, 23, 48, 65.1, 27, 29, 20),
]
LABELS = {
    'Bore': 'Bore', 'OuterDiameter': 'Outside diameter', 'Width': 'Width',
    'FlangeLength': 'Flange length', 'FlangeWidth': 'Flange width', 'FlangeThickness': 'Flange thickness',
    'BoltSpacing': 'Bolt spacing', 'HoleDiameter': 'Hole diameter', 'HousingDepth': 'Housing depth',
    'InsertWidth': 'Insert width', 'OuterRingWidth': 'Outer ring width', 'CenterHeight': 'Insert center height',
}
COMMENTS = {
    'OuterDiameter': 'Maximum diameter of the spherical UC insert. The flange extends beyond this diameter.',
    'Width': 'Full projection from the mounting surface to the collar end.',
    'FlangeLength': 'Full length across both lugs. Keep it larger than BoltSpacing plus HoleDiameter.',
    'FlangeWidth': 'Housing width across the minor axis.',
    'FlangeThickness': 'Thickness of both mounting lugs.',
    'BoltSpacing': 'Center distance between the two through holes. Match this in both files.',
    'HoleDiameter': 'Diameter of both mounting holes.',
    'HousingDepth': 'Distance from the mounting surface to the top of the cast housing.',
    'CenterHeight': 'Distance from the mounting surface to the insert center plane.',
    'OuterRingWidth': 'Axial width of the spherical ring.',
    'InsertWidth': 'Inner ring length including the locking collar.',
    'SeatDiameter': 'Shaft passage in the mounting plate. Starts 2 mm larger than the shaft.',
    'SeatDepth': 'Set to the plate thickness. Cutters extend below the mounting face.',
    'DiameterAllowance': 'Added once to the shaft passage diameter. Bolt holes stay unchanged.',
}


def mounting_holes(p, tool=False):
    for side, center in [('Left', '-BoltSpacing/2'), ('Right', 'BoltSpacing/2')]:
        options = (dict(operation='new', body_name='CUT TOOL - ' + side + ' bolt') if tool else
                   dict(operation='cut', targets=['Housing']))
        p.add('solid.cylinder', name=side + ' mounting hole', diameter='HoleDiameter',
              base=[center, 0, '-SeatDepth' if tool else -1],
              height='SeatDepth' if tool else 'FlangeThickness + 2 mm', **options)


def plate_tool():
    p = Part(SeatDiameter=1, SeatDepth=1, BoltSpacing=1, HoleDiameter=1, DiameterAllowance='0 mm')
    p.cylinder('Shaft passage', 'SeatDiameter + DiameterAllowance', 'SeatDepth', '-SeatDepth',
               body_name='CUT TOOL - Shaft')
    mounting_holes(p, tool=True)
    p.finish(['CUT TOOL - Shaft', 'CUT TOOL - Left bolt', 'CUT TOOL - Right bolt'], '#0aa5c9')
    return p


def housing(p):
    # External tangents connect the round mounting ears to the central boss.
    p.add('sketch.create', plane='XY', name='Two-bolt flange')
    p.add('sketch.arc.center_point', center=['BoltSpacing/2', 0],
          start=['EndX', '-EndY'], end=['EndX', 'EndY'])
    p.add('sketch.line', points=['a1.end', ['WebX', 'WebY']], infer=False)
    p.add('sketch.arc.center_point', center='origin', start='l1.end', end=['-WebX', 'WebY'])
    p.add('sketch.line', points=['a2.end', ['-EndX', 'EndY']], infer=False)
    p.add('sketch.arc.center_point', center=['-BoltSpacing/2', 0], start='l2.end', end=['-EndX', '-EndY'])
    p.add('sketch.line', points=['a3.end', ['-WebX', '-WebY']], infer=False)
    p.add('sketch.arc.center_point', center='origin', start='l3.end', end=['WebX', '-WebY'])
    p.add('sketch.line', points=['a4.end', 'a1.start'], infer=False)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.extrude', name='Mounting flange', distance='FlangeThickness', body_name='Housing')
    p.add('solid.cone', name='Cast boss', operation='join', base=[0, 0, 'FlangeThickness'],
          diameter='FlangeWidth * 0.99', top_diameter='BossDiameter',
          height='HousingDepth - FlangeThickness - Lip')
    p.cylinder('Raised rim', 'BossDiameter', 'Lip', 'HousingDepth - Lip', 'join')
    mounting_holes(p)
    p.bore('HousingDepth', 'OuterDiameter * 0.95')
    p.add('solid.sphere', name='Spherical seat', operation='cut',
          diameter='OuterDiameter + Gap', center=[0, 0, 'CenterHeight'])
    p.finish('Housing', '#315878', .59, material='Cast iron')


def insert(p):
    center = [0, 0, 'CenterHeight']
    p.cylinder('Outer ring blank', 'OuterDiameter + 1 mm', 'OuterRingWidth',
               'CenterHeight - OuterRingWidth/2', body_name='Outer ring')
    p.add('solid.sphere', name='Self-aligning surface', operation='intersect', targets=['Outer ring'],
          diameter='OuterDiameter', center=center)
    p.bore('Width', 'OuterTrack', targets=['Outer ring'])
    turn(p, 'Inner ring', [
        ('Bore/2 + EdgeBreak', 'Width - InsertWidth'), ('Bore/2', 'Width - InsertWidth + EdgeBreak'),
        ('Bore/2', 'Width - EdgeBreak'), ('Bore/2 + EdgeBreak', 'Width'),
        ('InnerTrack/2 - EdgeBreak', 'Width'), ('InnerTrack/2', 'Width - EdgeBreak'),
        ('InnerTrack/2', 'Width - InsertWidth + EdgeBreak'),
        ('InnerTrack/2 - EdgeBreak', 'Width - InsertWidth')])
    p.add('solid.torus', name='Raceways', operation='cut', targets=['Inner ring', 'Outer ring'],
          major='Pitch/2', minor='BallDiameter*0.51', center=center)
    p.finish(['Inner ring', 'Outer ring'], STEEL)
    p.add('solid.sphere', name='Bearing ball', operation='new', body_name='Ball 1',
          center=['Pitch/2', 0, 'CenterHeight'], diameter='BallDiameter')
    p.finish('Ball 1', CHROME, .15)
    p.add('solid.pattern.circular', name='Rolling elements', bodies=['Ball 1'], axis='Z',
          count=9, body_name_template='Ball {i}', body_name_start=2)
    for seal, z in [('Front seal', 'CenterHeight + OuterRingWidth*0.41'),
                    ('Back seal', 'CenterHeight - OuterRingWidth*0.49')]:
        p.cylinder(seal + ' blank', 'OuterTrack - Gap', 'OuterRingWidth*0.08', z, body_name=seal)
        p.bore('Width', 'InnerTrack + Gap', targets=[seal])
    polymer(p, ['Front seal', 'Back seal'], 'Seal rubber', '#252932', 1.2)
    for i, axis in enumerate([[1, 0, 0], [-.5, .866025403784, 0]], 1):
        screw = f'Lock screw {i}'
        def radial(name, radius, diameter, depth, **options):
            base = [f'({radius}) * {a}' for a in axis[:2]] + ['LockHeight']
            p.add('solid.cylinder', name=name, diameter=diameter, height=depth, axis=axis, base=base, **options)
        radial(f'Lock hole {i}', 0, 'LockSize + Gap', 'InnerTrack/2 + 1 mm',
               operation='cut', targets=['Inner ring'])
        radial(screw + ' blank', 'Bore/2', 'LockSize', '(InnerTrack - Bore)/2 + Gap', body_name=screw)
        radial(f'Drive recess {i}', 'InnerTrack/2 - LockSize*0.25', 'LockSize*0.52', 'LockSize*0.5',
               operation='cut', targets=[screw])
        p.finish(screw, '#43505f')


def geometry(dims):
    p = Part(**dims, EarRadius='(FlangeLength - BoltSpacing)/2',
             EndX='BoltSpacing/2 + EarRadius*(FlangeWidth - 2*EarRadius)/BoltSpacing',
             EndY='EarRadius*sqrt(1 - ((FlangeWidth - 2*EarRadius)/BoltSpacing)^2)',
             WebX='FlangeWidth/2*(FlangeWidth - 2*EarRadius)/BoltSpacing',
             WebY='FlangeWidth/2*EndY/EarRadius',
             BossDiameter='OuterDiameter + (FlangeWidth - OuterDiameter)*0.6', Lip='FlangeThickness*0.2',
             Pitch='(Bore + OuterDiameter)/2', BallDiameter='min(OuterRingWidth*0.54, (OuterDiameter - Bore)*0.27)',
             InnerTrack='Pitch - BallDiameter*0.64', OuterTrack='Pitch + BallDiameter*0.64',
             EdgeBreak='OuterRingWidth*0.04', Gap='OuterRingWidth*0.003',
             LockHeight='(Width + HousingDepth)/2', LockSize='(Width - HousingDepth)*0.59')
    housing(p)
    insert(p)
    return p


def verify(path, code, table, switch=None, tool=False):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('inspect.interference')
    depth = 'SeatDepth' if tool else 'Width'
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('parameters.change', changes={depth: mm(table[switch][depth] + 1)})
        p.add('inspect.measure')
    active, initial, _, *edits = run(p.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)

    def check(report, dims, delta=0):
        bodies = {b['name']: b for b in report['bodies']}
        assert len(bodies) == (3 if tool else 16) and not report.get('unmeasured_bodies')
        assert all(b['closed'] and b['volume_mm3'] > 0 and b['material'] != 'Default' for b in bodies.values())
        def check_box(name, sizes, x=0):
            box = bodies[name]['bbox']
            assert abs((box['max'][0] + box['min'][0])/2 - x) < .001
            for i, size in enumerate(sizes):
                assert abs(box['max'][i] - box['min'][i] - size) < .001, (name, dims, box)
        if tool:
            h = dims[depth] + delta
            check_box('CUT TOOL - Shaft', [dims['SeatDiameter']]*2 + [h])
            for sign, side in [(-1, 'Left'), (1, 'Right')]:
                check_box('CUT TOOL - ' + side + ' bolt', [dims['HoleDiameter']]*2 + [h], sign*dims['BoltSpacing']/2)
        else:
            check_box('Housing', [dims['FlangeLength'], dims['FlangeWidth'], dims['HousingDepth']])
            check_box('Outer ring', [dims['OuterDiameter']]*2 + [dims['OuterRingWidth']])
            assert abs(bodies['Inner ring']['bbox']['max'][2] - dims['Width'] - delta) < .001

    check(initial, table[code])
    if switch:
        activated, edit, resized = edits
        assert activated['matches'] and not edit['errors']
        check(resized, table[switch], 1)


def generate():
    folder = ROOT / 'bearings' / SLUG
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = header.splitlines()[0].removeprefix('name: ')
    lines = [header, 'variants:']
    units = {f'UCFL{n}': dict(zip(LABELS, dims, strict=True)) for n, *dims, bolt in ROWS}
    patterns = {code: dict(SeatDiameter=d['Bore']+2, SeatDepth=10, BoltSpacing=d['BoltSpacing'],
                           HoleDiameter=d['HoleDiameter']) for code, d in units.items()}
    with TemporaryDirectory() as temp:
        root = Path(temp)
        (root / 'variants').mkdir()
        (root / 'seats').mkdir()
        first, last = next(iter(units)), next(reversed(units))
        unit = template(geometry(units[first]), name, units, root)
        cutter = template(plate_tool(), name + ' plate tool', patterns, root)
        for doc in [unit, cutter]:
            for param in doc['params']:
                if param['name'] in COMMENTS:
                    param['comment'] = COMMENTS[param['name']]
        for number, *_, bolt in ROWS:
            code = f'UCFL{number}'
            key = code.lower()
            model = root / ('model.sc' if code == first else f'variants/{key}.sc')
            seat = f'seats/{key}.sc'
            dims, holes = units[code], patterns[code]
            activate(unit, code, dims, model)
            activate(cutter, code, holes, root / seat)
            switch = last if code == first else first if code == last else None
            verify(model, code, units, switch)
            verify(root / seat, code, patterns, switch, tool=True)
            specs = {label: mm(dims[k]) for k, label in LABELS.items()}
            specs.update(Insert=f'UC{number}', Housing=f'FL{max(number,204)}', Material='Cast iron and steel')
            mounting = {'Shaft diameter': specs['Bore'], 'Shaft passage': mm(holes['SeatDiameter']),
                        'Bolt spacing': specs['Bolt spacing'], 'Hole diameter': specs['Hole diameter'],
                        'Mounting bolt': f'M{bolt}', 'Plate thickness': mm(holes['SeatDepth'])}
            variant = dict(id=key, options={'Bearing number': code}, specs=specs, seatModel=seat, seat=mounting)
            lines.append('  - ' + json.dumps(variant))
            print('Checked', code, flush=True)
        for source in root.rglob('*.sc'):
            if source.name != 'template.sc':
                target = folder / source.relative_to(root)
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(source.read_bytes())
        item.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    generate()

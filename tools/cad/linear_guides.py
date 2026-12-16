"""Build editable linear guides and verify stroke, envelopes and body clearances."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import mm
from motion import BRONZE, CHROME, ROOT, STEEL, Part, run
from special_bearings import polymer

GROUP = ROOT / 'linear-guides'
# MGN nominal assembly and mounting dimensions in mm. Each C/H tuple contains
# longitudinal mounting pitch, steel block length and total carriage length.
# Width, H, H1, W, B, M, thread depth, HR, counterbore D/h, P, E, C, H.
MGN = [
    (12, 13, 3, 27, 20, 3, 3.5, 8, 6, 4.5, 25, 10, (15, 21.7, 34.7), (20, 32.4, 45.4)),
    (7, 8, 1.5, 17, 12, 2, 2.5, 4.8, 4.2, 2.3, 15, 5, (8, 13.5, 22.5), (13, 21.8, 30.8)),
    (9, 10, 2, 20, 15, 3, 3, 6.5, 6, 3.5, 20, 7.5, (10, 18.9, 28.9), (16, 29.9, 39.9)),
    (15, 16, 4, 32, 25, 3, 4, 10, 6, 4.5, 40, 15, (20, 26.7, 42.1), (25, 43.4, 58.8)),
]


def miniature_rows():
    for w, h, bottom, width, across, bolt, depth, hr, cb, cb_depth, pitch, end, short, long in MGN:
        for style, (along, steel, overall) in [('H', long), ('C', short)]:
            for length in (150, 300):
                yield f'MGN{w}{style}-{length}', dict(
                    Length=length, Position=0, RailWidth=w, RailHeight=hr, RailPitch=pitch, EndMargin=end,
                    RailHole=bolt+.4, Counterbore=cb, CounterDepth=cb_depth, Height=h, Skirt=bottom,
                    BlockWidth=width, BlockLength=overall, CoreLength=steel, PitchX=along, PitchY=across,
                    MountHole=bolt, MountDepth=depth)


def basic_rows(key, prefix, sizes):
    for size in sizes:
        for length in (100, 200):
            yield f'{prefix}{size}-{length}', dict(Length=length, Position=0, **{key: size})


def twin_rows():
    for code, dims in basic_rows('Diameter', 'D', [10, 6, 8, 12]):
        yield code, dict(**dims, ShaftSpacing=3.5*dims['Diameter'])


def travel(p, end='0 mm'):
    p.add('parameters.add', name='Travel', expression=f'Length - BlockLength - 2 * ({end})')
    p.add('parameters.add', name='Offset', expression='max(-Travel/2, min(Travel/2, Position))')


def target(body, operation):
    return dict(operation=operation, **({'body_name': body} if operation == 'new' else {'targets': [body]}))


def box(p, body, corner, length, width, height, op='new', name=None):
    p.add('solid.box', name=name or body, corner=corner, length=length, width=width, height=height,
          **target(body, op))


def rod(p, body, base, length, diameter, op='new', name=None):
    p.add('solid.cylinder', name=name or body, axis='X', base=base, height=length, diameter=diameter,
          **target(body, op))


def section(p, body, x, length, outline):
    p.add('sketch.create', name=body + ' section', plane='YZ', offset=x)
    p.add('sketch.line', closed=True, infer=False, points=outline)
    p.add('sketch.finish')
    p.add('solid.extrude', name=body, operation='new', body_name=body, distance=length)


def plate(p, body, x, length, width, bottom, top, bevel):
    y = f'{width}/2'
    section(p, body, x, length, [
        ['-'+y, bottom], [y, bottom], [y, f'{top}-{bevel}'],
        [f'{y}-{bevel}', top], [f'-{y}+{bevel}', top], ['-'+y, f'{top}-{bevel}']])


def hole(p, body, name, x, y, z, diameter, height):
    p.add('solid.cylinder', name=name, diameter=diameter, base=[x, y, z], height=height,
          operation='cut', targets=[body])


def mounts(p):
    for n, x in enumerate(['Offset-PitchX/2', 'Offset+PitchX/2']):
        for m, y in enumerate(['-PitchY/2', 'PitchY/2']):
            hole(p, 'Carriage', f'Payload hole {2*n+m+1}', x, y, 'Height-MountDepth', 'MountHole',
                 'MountDepth + 1 mm')


def foot_holes(p, body):
    for label, y in [('Left', '-FootPitch/2'), ('Right', 'FootPitch/2')]:
        name = label + ' foot hole'
        hole(p, body, name, '-Length*0.42', y, -1, 'FootHole', 'BaseHeight+2 mm')
        p.add('solid.pattern.rectangular', name=label+' mounting row', features=[name],
              dir1=[1, 0, 0], count1=4, spacing1='Length*0.28')


def miniature(dims):
    p = Part(**dims, Clearance=.1, CapLength='(BlockLength-CoreLength)/2', CapWidth='BlockWidth-0.5 mm',
             Bevel='RailWidth*0.07', SlotWidth='RailWidth+2*Clearance')
    travel(p)
    p.add('parameters.add', name='HoleCount', unit='', expression='floor((Length-2*EndMargin)/RailPitch)+1')
    p.add('parameters.add', name='FirstHole', expression='-(HoleCount-1)*RailPitch/2')
    plate(p, 'Rail', '-Length/2', 'Length', 'RailWidth', 0, 'RailHeight', 'Bevel')
    for side, y in [('Left', '-RailWidth/2'), ('Right', 'RailWidth/2')]:
        rod(p, 'Rail', ['-Length/2-1 mm', y, 'RailHeight*0.57'], 'Length+2 mm', 'RailWidth*0.20',
            'cut', side+' raceway')
    hole(p, 'Rail', 'Rail fixing', 'FirstHole', 0, -1, 'RailHole', 'RailHeight+2 mm')
    hole(p, 'Rail', 'Head recess', 'FirstHole', 0, 'RailHeight-CounterDepth', 'Counterbore',
         'CounterDepth+1 mm')
    p.add('solid.pattern.rectangular', name='Rail fixing pattern', features=['Rail fixing', 'Head recess'],
          dir1=[1, 0, 0], count1='HoleCount', spacing1='RailPitch')
    for name, start, length, width, top in [
        ('Carriage', 'Offset-CoreLength/2', 'CoreLength', 'BlockWidth', 'Height'),
        ('Front cap', 'Offset-BlockLength/2', 'CapLength', 'CapWidth', 'Height-0.4 mm'),
        ('Rear cap', 'Offset+CoreLength/2', 'CapLength', 'CapWidth', 'Height-0.4 mm')
    ]:
        plate(p, name, start, length, width, 'Skirt', top, 'Bevel')
        box(p, name, [start+'-1 mm', '-SlotWidth/2', 0], length+'+2 mm', 'SlotWidth',
            'RailHeight+Clearance', 'cut', name+' passage')
    mounts(p)
    p.finish('Rail', CHROME)
    p.finish('Carriage', STEEL)
    polymer(p, ['Front cap', 'Rear cap'], 'End cap polymer', '#a23632', 1.25)
    return p


def supported(dims):
    p = Part(**dims, Clearance=.05, BlockLength='Diameter*3', BlockWidth='Diameter*2.4',
             BaseWidth='Diameter*2.9', BaseHeight='Diameter*0.25', CenterHeight='Diameter*1.4',
             Height='Diameter*2.4', Skirt='Diameter*0.65', LinerOD='Diameter*1.36',
             PitchX='Diameter*2', PitchY='Diameter*1.65', MountHole='Diameter*0.32',
             MountDepth='Diameter*0.48', FootPitch='Diameter*2.2', FootHole='Diameter*0.32')
    travel(p)
    box(p, 'Support', ['-Length/2', '-BaseWidth/2', 0], 'Length', 'BaseWidth', 'BaseHeight')
    box(p, 'Support', ['-Length/2', '-Diameter*0.25', 'BaseHeight'], 'Length', 'Diameter*0.5',
        'CenterHeight-BaseHeight', 'join', 'Support rib')
    rod(p, 'Support', ['-Length/2-1 mm', 0, 'CenterHeight'], 'Length+2 mm', 'Diameter', 'cut', 'Saddle')
    foot_holes(p, 'Support')
    rod(p, 'Shaft', ['-Length/2', 0, 'CenterHeight'], 'Length', 'Diameter')
    plate(p, 'Carriage', 'Offset-BlockLength/2', 'BlockLength', 'BlockWidth', 'Skirt', 'Height', 'Diameter*0.2')
    rod(p, 'Liner', ['Offset-BlockLength/2', 0, 'CenterHeight'], 'BlockLength', 'LinerOD')
    for body, bore in [('Carriage', 'LinerOD'), ('Liner', 'Diameter+2*Clearance')]:
        rod(p, body, ['Offset-BlockLength/2-1 mm', 0, 'CenterHeight'], 'BlockLength+2 mm', bore,
            'cut', body+' bore')
        box(p, body, ['Offset-BlockLength/2-1 mm', '-Diameter*0.36', 0], 'BlockLength+2 mm',
            'Diameter*0.72', 'CenterHeight', 'cut', body+' opening')
    mounts(p)
    p.finish('Support', STEEL, material='Aluminum')
    p.finish('Shaft', CHROME)
    p.finish('Liner', BRONZE)
    p.finish('Carriage', '#53677f', material='Aluminum')
    return p


def twin(dims):
    p = Part(**dims, Clearance=.05, BlockLength='Diameter*2.6', BlockWidth='ShaftSpacing+Diameter*2',
             EndWidth='Diameter', Height='Diameter*2.5', CenterHeight='Diameter*1.3',
             LinerOD='Diameter*1.4', PitchX='Diameter*1.7', PitchY='ShaftSpacing*0.60',
             MountHole='Diameter*0.34', MountDepth='Diameter*0.45', FootHole='Diameter*0.38')
    travel(p, 'EndWidth')
    for end, start in [('Front support', '-Length/2'), ('Rear support', 'Length/2-EndWidth')]:
        plate(p, end, start, 'EndWidth', 'BlockWidth', 0, 'Diameter*2.1', 'Diameter*0.32')
        for side, y in [('Left', '-ShaftSpacing/4'), ('Right', 'ShaftSpacing/4')]:
            hole(p, end, end+' '+side+' hole', start+'+EndWidth/2', y, -1, 'FootHole', 'Height+2 mm')
    plate(p, 'Carriage', 'Offset-BlockLength/2', 'BlockLength', 'BlockWidth', 'Diameter*0.35',
          'Height', 'Diameter*0.20')
    for side, y in [('Left', '-ShaftSpacing/2'), ('Right', 'ShaftSpacing/2')]:
        rod(p, side+' shaft', ['-Length/2', y, 'CenterHeight'], 'Length', 'Diameter')
        rod(p, side+' liner', ['Offset-BlockLength/2', y, 'CenterHeight'], 'BlockLength', 'LinerOD')
        for body, bore in [('Front support', 'Diameter'), ('Rear support', 'Diameter'),
                           ('Carriage', 'LinerOD'), (side+' liner', 'Diameter+2*Clearance')]:
            rod(p, body, ['-Length/2-1 mm', y, 'CenterHeight'], 'Length+2 mm', bore, 'cut',
                body+' seat '+side)
    mounts(p)
    p.finish(['Front support', 'Rear support'], '#465061', material='Aluminum')
    p.finish(['Left shaft', 'Right shaft'], CHROME)
    p.finish(['Left liner', 'Right liner'], BRONZE)
    p.finish('Carriage', STEEL, material='Aluminum')
    return p


def dovetail(dims):
    p = Part(**dims, Clearance=.1, BlockLength='BaseWidth*1.15', BlockWidth='BaseWidth*0.78',
             BaseHeight='BaseWidth*0.15', FlankHeight='BaseWidth*0.17', Height='BaseWidth*0.5',
             Neck='BaseWidth*0.16', Crown='Neck+FlankHeight*tan(30 deg)', Top='BaseHeight+FlankHeight',
             PitchX='BaseWidth*0.78', PitchY='BaseWidth*0.48', MountHole='BaseWidth*0.1',
             MountDepth='BaseWidth*0.115', FootPitch='BaseWidth*0.80', FootHole='BaseWidth*0.105',
             GibBack='Crown+2*Clearance+BaseWidth*0.04', Adjuster='BaseWidth*0.075',
             StopDiameter='BaseWidth*0.1', StopCenter='Length/2-StopDiameter')
    travel(p, '1.5*StopDiameter')
    section(p, 'Bed', '-Length/2', 'Length', [
        ['-BaseWidth/2', 0], ['BaseWidth/2', 0], ['BaseWidth/2', 'BaseHeight'], ['Neck', 'BaseHeight'],
        ['Crown', 'Top'], ['-Crown', 'Top'], ['-Neck', 'BaseHeight'], ['-BaseWidth/2', 'BaseHeight']])
    foot_holes(p, 'Bed')
    section(p, 'Carriage', 'Offset-BlockLength/2', 'BlockLength', [
        ['-BlockWidth/2', 'BaseHeight+Clearance'], ['-Neck-2*Clearance', 'BaseHeight+Clearance'],
        ['-Crown-2*Clearance', 'Top+Clearance'], ['GibBack', 'Top+Clearance'],
        ['GibBack', 'BaseHeight+Clearance'], ['BlockWidth/2', 'BaseHeight+Clearance'],
        ['BlockWidth/2', 'Height-BaseWidth*0.04'], ['BlockWidth/2-BaseWidth*0.04', 'Height'],
        ['-BlockWidth/2+BaseWidth*0.04', 'Height'], ['-BlockWidth/2', 'Height-BaseWidth*0.04']])
    mounts(p)
    # The inclined face bears on the way, the three flat tips on its back.
    section(p, 'Side gib', 'Offset-BlockLength/2+Clearance', 'BlockLength-2*Clearance', [
        ['Neck+2*Clearance', 'BaseHeight+Clearance'], ['GibBack', 'BaseHeight+Clearance'],
        ['GibBack', 'Top+Clearance'], ['Crown+2*Clearance', 'Top+Clearance']])
    for i, x in enumerate(('Offset-PitchX/2','Offset','Offset+PitchX/2'),1):
        screw = f'Gib screw {i}'
        z = '(Top+BaseHeight)/2+Clearance'
        p.add('solid.cylinder',name=screw+' tap',axis='Y',operation='cut',targets=['Carriage'],
              base=[x,'GibBack-1 mm',z],diameter='Adjuster',height='BlockWidth/2-GibBack+2 mm')
        p.add('solid.cylinder',name=screw,axis='Y',operation='new',body_name=screw,
              base=[x,'GibBack',z],diameter='Adjuster',height='BlockWidth/2-GibBack')
        box(p,screw,[x+'-Adjuster','BlockWidth/2-Adjuster/5',z+'-Adjuster/10'],
            '2*Adjuster','Adjuster','Adjuster/5','cut',screw+' slot')
        p.finish(screw,'#444f5b')
    for end, x in [('Front','-StopCenter'),('Rear','StopCenter')]:
        pin = end+' stop pin'
        hole(p,'Bed',pin+' seat',x,0,'BaseHeight','StopDiameter','Top')
        p.add('solid.cylinder',name=pin,operation='new',body_name=pin,base=[x,0,'BaseHeight'],
              diameter='StopDiameter',height='FlankHeight+StopDiameter*.8')
        p.finish(pin,'#444f5b')
    p.finish('Side gib',CHROME)
    p.finish('Bed', STEEL)
    p.finish('Carriage', BRONZE)
    return p


GUIDES = {
    'miniature-linear-guide': (miniature, dict(miniature_rows()), 4),
    'supported-round-guide': (supported, dict(basic_rows('Diameter', 'D', [12, 8, 10, 16, 20])), 4),
    'twin-rod-slide': (twin, dict(twin_rows()), 7),
    'dovetail-slide': (dovetail, dict(basic_rows('BaseWidth', 'W', [30, 20, 40, 50])), 8)
}


def dimensions(shape, d):
    """Independent check of assembly width, height, stroke and mounting pattern."""
    diameter = d.get('Diameter')
    length = d['Length']
    if shape == miniature:
        return (d['BlockWidth'], d['Height'], length-d['BlockLength'], d['PitchX'], d['PitchY'], d['MountHole'])
    if shape == supported:
        return (diameter*2.9, diameter*2.4, length-diameter*3, diameter*2, diameter*1.65, diameter*.32)
    if shape == twin:
        spacing = d['ShaftSpacing']
        return (spacing+diameter*2, diameter*2.5, length-diameter*4.6, diameter*1.7, spacing*.6, diameter*.34)
    width = d['BaseWidth']
    return (width, width*.5, length-width*1.45, width*.78, width*.48, width*.1)


def variant(shape, code, d):
    width, height, stroke, pitch_x, pitch_y, hole_size = dimensions(shape, d)
    if shape == miniature:
        options = {'Block': code.split('-')[0]}
        seat = {'Rail pitch': mm(d['RailPitch']), 'Rail hole': mm(d['RailHole']),
                'Counterbore': f"{mm(d['Counterbore'])} × {mm(d['CounterDepth'])} deep"}
        material = 'Steel and polymer'
    elif shape == dovetail:
        options = {'Base width': mm(width)}
        seat = {'Foot hole': mm(width*.105), 'Mounting row spacing': mm(width*.8),
                'Stop pin diameter': mm(width*.1), 'Gib screw diameter': mm(width*.075)}
        material = 'Steel and bronze'
    else:
        options = {'Shaft diameter': mm(d['Diameter'])}
        if shape == twin:
            seat = {'Foot hole': mm(d['Diameter']*.38), 'Shaft spacing': mm(d['ShaftSpacing'])}
        else:
            seat = {'Foot hole': mm(d['Diameter']*.32), 'Mounting row spacing': mm(d['Diameter']*2.2)}
        material = 'Steel, aluminum and bronze'
    options['Length'] = mm(d['Length'])
    specs = {'Material': material, 'Overall width': mm(width), 'Overall height': mm(height), 'Travel': mm(stroke)}
    if shape == miniature:
        specs.update({'Rail width': mm(d['RailWidth']), 'Block length': mm(d['BlockLength'])})
    seat['Block pattern X × Y'] = mm(pitch_x) + ' × ' + mm(pitch_y)
    seat['Block holes'] = f'4 × M{hole_size:g}' if shape == miniature else '4 × Ø' + mm(hole_size)
    return dict(id=code.lower(), options=options, specs=specs, seat=seat)


def verify(path, code, table, shape, count, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('inspect.interference')
    # Resize while commanding a position beyond the end stop.
    length = table[code]['Length']+50
    p.add('parameters.change', changes={'Length': mm(length), 'Position': mm(length)})
    p.add('inspect.measure')
    p.add('inspect.interference')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
        p.add('inspect.interference')
    active, initial, _, edit, moved, _, *results = run(p.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)
    assert not edit['errors'], (code, edit)

    def check(report, dims, at_limit=False):
        width, height, stroke, *_ = dimensions(shape, dims)
        assert stroke > 0 and report['body_count'] == count and not report.get('unmeasured_bodies')
        bodies = report['bodies']
        for body in bodies:
            assert body['closed'] and body['volume_mm3'] > 0 and body['material'] != 'Default'
        for axis, expected in enumerate((dims['Length'], width, height)):
            span = max(b['bbox']['max'][axis] for b in bodies) - min(b['bbox']['min'][axis] for b in bodies)
            assert abs(span-expected) < .001, (code, axis, span, expected)
        block = next(b['bbox'] for b in bodies if b['name'] == 'Carriage')
        center = (block['max'][0]+block['min'][0])/2
        assert abs(center-(stroke/2 if at_limit else 0)) < .001, (code, center, stroke)

    check(initial, table[code])
    check(moved, dict(table[code], Length=length), True)
    if switch:
        activated, switched, _ = results
        assert activated['matches']
        check(switched, table[switch])


def build(slug):
    shape, table, count = GUIDES[slug]
    folder = GROUP / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = next(line[6:] for line in header.splitlines() if line.startswith('name: '))
    lines = [header, 'variants:']
    codes = list(table)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        part = shape(table[codes[0]])
        doc = template(part, name, table, root)
        notes = {
            'Length': 'Overall length along X. Keep Travel positive.',
            'Position': 'Signed distance from midspan. Offset is limited to half the travel either way.',
            'Travel': 'Total stroke with the full carriage on the guide.',
            'RailPitch': 'Distance between adjacent rail fixing holes.',
            'EndMargin': 'Minimum distance from an end to the first rail hole.',
            'ShaftSpacing': 'Shaft center distance. Keep at least three times the shaft diameter.',
            'Clearance': 'Layout allowance between sliding surfaces.',
            'PitchX': 'Carriage hole spacing along the guide.',
            'PitchY': 'Carriage hole spacing across the guide.'
        }
        for param in doc['params']:
            if param['name'] in notes:
                param['comment'] = notes[param['name']]
        for i, (code, dims) in enumerate(table.items()):
            row = variant(shape, code, dims)
            path = root / ('model.sc' if i == 0 else f"variants/{row['id']}.sc")
            path.parent.mkdir(exist_ok=True)
            activate(doc, code, dims, path)
            switch = codes[-1] if i == 0 else codes[0] if i == len(table)-1 else None
            verify(path, code, table, shape, count, switch)
            lines.append('  - ' + json.dumps(row, ensure_ascii=False))
            print('Checked', slug, code, flush=True)
        for source in root.rglob('*.sc'):
            if source.name != 'template.sc':
                target_path = folder / source.relative_to(root)
                target_path.parent.mkdir(exist_ok=True)
                target_path.write_bytes(source.read_bytes())
        item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=GUIDES)
    item = parser.parse_args().item
    for slug in ([item] if item else GUIDES):
        build(slug)

"""Build and check DIN 7993 round-wire rings in free and seated states."""
import argparse
import json
from math import asin, pi, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from hardware import mm
from motion import Part, run

ROOT = Path(__file__).resolve().parents[2] / 'catalog' / 'fastening' / 'retaining-rings'
# DIN 7993, mm. Nominal sizes, wire diameter, groove radius, diametral
# interference, approximate free end gaps for A (shaft) and B (bore).
# The selected series has groove depth equal to half the wire diameter.
SERIES = [
    ((20,),             2,   1.1, .3, 3, 10),
    ((4, 5, 6),         .8,   .5, .1, 1, None),
    ((7, 8, 10),        .8,   .5, .1, 2, 4),
    ((12, 14),          1,    .6, .2, 3, 6),
    ((16, 18),          1.6,  .9, .2, 3, 8),
    ((22, 25, 28, 30),  2,   1.1, .3, 3, 10),
    ((35, 40),          2.5, 1.4, .4, 4, 12),
    ((45, 50),          2.5, 1.4, .5, 4, 16),
    ((60,),             3.2, 1.8, .7, 4, 20),
    ((80,),             3.2, 1.8, .8, 5, 25),
    ((100, 125),        3.2, 1.8,  1, 5, 32),
]
NOMINAL = {'A': 'ShaftDiameter', 'B': 'BoreDiameter'}
NOTES = {
    'ShaftDiameter': 'Nominal shaft diameter outside the groove.',
    'BoreDiameter': 'Nominal bore diameter outside the groove.',
    'Installed': '0 = free ring. 1 = seated in the nominal groove.',
    'WireDiameter': 'Round section diameter and axial thickness.',
    'Preload': 'Positive difference between free and seated diameters in mm.',
    'FreeGap': 'Approximate spacing between the two parallel end faces at rest.',
    'GrooveRadius': 'Radius of the round seat. Keep at least half the wire diameter.',
    'GrooveWidth': 'Chord at the nominal shaft or bore surface.',
    'GrooveDiameter': 'Diameter at the deepest point of the round seat.',
    'FreeDiameter': 'Unloaded inside diameter on shafts or outside diameter in bores.',
    'Gap': 'End spacing estimated by conserving the centerline arc length.'
}


def rows(form):
    for sizes, wire, radius, preload, gap_a, gap_b in SERIES:
        gap = gap_a if form == 'A' else gap_b
        if gap is not None:
            for size in sizes:
                yield f'{form}{size}', {NOMINAL[form]: size, 'WireDiameter': wire,
                                        'FreeGap': gap, 'Preload': preload, 'GrooveRadius': radius}


def geometry(form, dims):
    nominal = NOMINAL[form]
    sign = '-' if form == 'A' else '+'
    p = Part(**dims)
    p.add('parameters.add', name='Installed', expression='0', unit='')
    for name, expr in dict(
        GrooveDepth='WireDiameter/2',
        GrooveDiameter=f'{nominal} {sign} 2*GrooveDepth',
        GrooveWidth='2*sqrt(GrooveDepth*(2*GrooveRadius-GrooveDepth))',
        FreeDiameter=f'GrooveDiameter {sign} Preload',
        FreePitch=f'{nominal} {sign} Preload',
        Pitch=f'if(Installed, {nominal}, FreePitch)',
        ArcLength='(pi-asin(FreeGap/FreePitch)/(1 rad))*FreePitch',
        Gap='Pitch*sin((pi-ArcLength/Pitch)*1 rad)'
    ).items():
        p.add('parameters.add', name=name, expression=expr)
    body = 'Shaft snap ring' if form == 'A' else 'Bore snap ring'
    p.add('solid.torus', name='Round wire', body_name=body, major='Pitch/2', minor='WireDiameter/2',
          center=[0, 0, 'WireDiameter/2'])
    p.add('solid.box', name='End gap', operation='cut', corner=['-Gap/2', 0, -1],
          length='Gap', width='Pitch', height='WireDiameter+2 mm')
    p.add('material.create', name='Spring steel', density_g_cm3=7.85, color='#677382')
    p.finish(body, '#677382', material='Spring steel')
    return p


def variant(form, d):
    size = d[NOMINAL[form]]
    wire, r = d['WireDiameter'], d['GrooveRadius']
    depth = wire/2
    sign = -1 if form == 'A' else 1
    groove = size + sign*wire
    pitch = size + sign*d['Preload']
    label = 'Shaft diameter' if form == 'A' else 'Bore diameter'
    return dict(id=f'd{size}', options={label: mm(size)},
                specs={'Material': 'Spring steel', 'Thickness': mm(wire),
                       'Free inside diameter': mm(pitch-wire), 'Free outside diameter': mm(pitch+wire),
                       'Approximate free gap': mm(d['FreeGap'])},
                seat={'Groove diameter': mm(groove), 'Groove radius': mm(r), 'Groove depth': mm(depth),
                      'Groove width': mm(round(2*sqrt(depth*(2*r-depth)), 4))})


def verify(path, form, code, table, switch):
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('parameters.change', changes={'Installed': '1'})
    p.add('inspect.measure')
    if switch:
        p.add('config.activate', row=switch, refuse_failures=True)
        p.add('inspect.measure')
    active, free, edit, seated, *extra = run(p.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table)
    assert not edit['errors'], edit

    def check(report, d, installed):
        size, wire, preload = d[NOMINAL[form]], d['WireDiameter'], d['Preload']
        free_pitch = size-preload if form == 'A' else size+preload
        pitch = size if installed else free_pitch
        length = free_pitch*(pi-asin(d['FreeGap']/free_pitch))
        gap = pitch*sin(pi-length/pitch)
        assert 0 < gap < pitch-wire
        body, = report['bodies']
        assert body['closed'] and body['material'] == 'Spring steel' and body['face_types']['plane'] == 2
        # The two planar cuts slightly skew the faces relative to the wire.
        assert abs(body['volume_mm3']/(pi*(wire/2)**2*length)-1) < .002, (code, body)
        low, high = body['bbox']['min'], body['bbox']['max']
        radius = (pitch+wire)/2
        for actual, expected in zip(low+high, [-radius, -radius, 0, radius,
                                               sqrt(radius**2-(gap/2)**2), wire], strict=True):
            assert abs(actual-expected) < .001, (code, installed, actual, expected)

    check(free, table[code], False)
    check(seated, table[code], True)
    if switch:
        changed, report = extra
        assert changed['matches']
        check(report, table[switch], True)


def build(form):
    slug = 'shaft-wire-ring' if form == 'A' else 'bore-wire-ring'
    folder = ROOT / slug
    item = folder / 'item.yml'
    header = item.read_text().split('\nvariants:')[0].rstrip()
    name = next(line[6:] for line in header.splitlines() if line.startswith('name: '))
    table = dict(rows(form))
    codes = list(table)
    lines = [header, 'variants:']
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        doc = template(geometry(form, table[codes[0]]), f'DIN 7993 {name}', table, root)
        for param in doc['params']:
            if param['name'] in NOTES:
                param['comment'] = NOTES[param['name']]
        # Keep the free/seated toggle independent of the nominal size selector.
        doc['favorites'].insert(1, 'Installed')
        doc['configs']['rules'] = [dict(
            id='ring-state', name='Select 0 for free or 1 for seated', enabled=True,
            enforce_on_edit=True, length_unit='mm', condition=dict(type='always'),
            effect=dict(type='allow_parameter_values', parameter='Installed', expressions=['0', '1']))]
        for i, (code, dims) in enumerate(table.items()):
            row = variant(form, dims)
            file = root / ('model.sc' if i == 0 else f"variants/{row['id']}.sc")
            file.parent.mkdir(exist_ok=True)
            activate(doc, code, dims, file)
            switch = codes[-1] if i == 0 else codes[0] if i == len(codes)-1 else None
            verify(file, form, code, table, switch)
            lines.append('  - ' + json.dumps(row, ensure_ascii=False))
            print('Checked', slug, code, flush=True)
        for file in root.rglob('*.sc'):
            if file.name != 'template.sc':
                target = folder / file.relative_to(root)
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(file.read_bytes())
        item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--form', choices=NOMINAL)
    selected = parser.parse_args().form
    for form in ([selected] if selected else NOMINAL):
        build(form)

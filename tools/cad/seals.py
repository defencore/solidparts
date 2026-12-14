"""Rebuild SolidParts seal models and their size tables from nominal dimensions in millimetres."""
from math import isclose, pi
from pathlib import Path
import json
import shutil
import tempfile

from hardware import build, command, evaluate, mm, profile, round_body

ROOT = Path(__file__).resolve().parents[2] / 'catalog' / 'sealing'

# Free ID and cross section in mm. Oil-resistant soft Buna-N, 50A.
RINGS = (10, 6, 8, 12, 14, 16, 18, 20)

# Screw size, outside diameter and midpoint of the specified thickness range.
CRUSH = [
    (10, 16.2, 1.5), (5, 10.2, 1),
    (6, 10.2, 1), (6, 12.2, 1),
    (8, 12.2, 1), (8, 14.2, 1),
    (10, 14.2, 1), (12, 16.2, 1.5),
    (12, 18.2, 1.5), (14, 20.2, 1.5),
    (16, 22.2, 1.5), (18, 24.2, 1.5),
    (20, 26.2, 1.5),
]

# Spring-loaded seals with acrylic-coated steel case. Shaft, bore, width.
ROTARY = [
    (20, 35, 7), (12, 22, 7), (12, 25, 7),
    (15, 28, 7), (15, 32, 7), (20, 30, 7),
    (20, 40, 7), (25, 35, 7), (25, 38, 7),
    (25, 40, 7), (25, 52, 8), (30, 40, 7),
    (30, 45, 8), (30, 47, 7),
]


def finish(body, material, color, rubber=False):
    return [command('material.assign', bodies=[body], material=material),
            command('appearance.assign', bodies=[body], color=color,
                    pbr=dict(metallic=0 if rubber else .83, roughness=.62 if rubber else .32, dielectric_ior=1.5))]


def elastomer(body):
    return [command('material.create', name='Buna-N', density_g_cm3=1.25, color='#282d36'),
            *finish(body, 'Buna-N', '#282d36', True)]


def ring():
    return [command('solid.torus', name='Round cross section', body_name='O-ring',
                    major='(Bore + Height)/2', minor='Height/2', center=[0, 0, 'Height/2']),
            *elastomer('O-ring')]


def washer():
    return [*round_body('Crush washer', {}), *finish('Crush washer', 'Copper', '#d4855c')]


def rotary():
    # Normalized radial and axial coordinates keep the illustrative internals
    # independent of the nominal shaft, housing and width dimensions.
    def section(name, points):
        coords = [[f'Bore/2 + Band*{r}', f'-Height*{z}'] for r,z in points]
        return [*profile(name + ' section', coords),
                command('solid.revolve', axis='Z', operation='new', name='Form ' + name, body_name=name)]
    return [
        command('parameters.add', name='Band', expression='(Outer - Bore)/2'),
        *section('Steel case', [(.46,0),(.96,0),(1,.05),(1,.94),(.96,1),(.82,1),(.78,.95),(.78,.15),(.46,.15)]),
        *finish('Steel case', 'Steel', '#298260'),
        *section('Sealing lip', [(.16,0),(.46,0),(.46,.15),(.78,.15),(.78,.24),(.49,.24),
                                 (.32,.38),(.36,.57),(.36,.78),(.29,.9),(.16,.9),(0,.67),
                                 (.11,.42),(.07,.1)]),
        *elastomer('Sealing lip'),
        command('solid.torus', name='Spring envelope', operation='new', body_name='Spring',
                major='Bore/2 + Band*0.425', minor='Band*0.065', center=[0,0,'Height*0.675']),
        *finish('Spring', 'Steel', '#b9bdc6'),
    ]


def sizes(slug):
    if slug == 'o-ring':
        for d in RINGS:
            for h in (2, 1.5):
                yield dict(Bore=d, Height=h), dict(id=f'd{d}-cs{int(h*10)}',
                    options={'Inside diameter':mm(d), 'Cross section':mm(h)},
                    specs={'Outside diameter':mm(d+2*h), 'Hardness':'50A', 'Material':'Buna-N'},
                    seat={'State':'Uncompressed', 'Section':'Round'})
    elif slug == 'copper-sealing-washer':
        for d, od, h in CRUSH:
            yield dict(Bore=d+.2, Outer=od, Height=h, EdgeBreak=.04), dict(
                id=f'm{d}-od{round(od*10)}',
                options={'Screw size':'M'+str(d), 'Outside diameter':mm(od)},
                specs={'Bore':mm(d+.2), 'Thickness':mm(h), 'Thickness range':f'{h-.2:g}–{h+.2:g} mm', 'Material':'Copper'},
                seat={'State':'Before compression', 'Radial clearance':'0.1 mm'})
    else:
        for d, od, h in ROTARY:
            yield dict(Bore=d, Outer=od, Height=h), dict(id=f'd{d}-{od}',
                options={'Shaft diameter':mm(d),'Housing bore':mm(od)},
                specs={'Width':mm(h),'Material':'Buna-N','Hardness':'75A','Case':'Acrylic-coated steel','Spring':'Steel'},
                seat={'Minimum bore width':mm(h+.3),'Mount':'Press fit'})


def check(model, p, slug, edit=0):
    h = p['Height'] + edit
    report = evaluate(model, '--param', 'Height='+mm(h)) if edit else evaluate(model)
    bodies = report['bodies']
    assert len(bodies) == (3 if slug == 'rotary-shaft-seal' else 1)
    assert all(b['closed'] and b['volume_mm3'] > 0 and b['material'] != 'Default' for b in bodies)
    assert not any(f['error'] or f['warning'] for f in report['timeline'])
    assert all(s['dof'] == 0 and s['wires_ok'] for s in report['sketches'])
    outer = p.get('Outer', p['Bore'] + 2*h)
    for i, span in enumerate([outer, outer, h]):
        lo = min(b['bbox']['min'][i] for b in bodies)
        hi = max(b['bbox']['max'][i] for b in bodies)
        assert abs(hi-lo-span) < .001 and abs(lo - (0 if i==2 else -span/2)) < .001
    if slug == 'o-ring':
        assert isclose(bodies[0]['volume_mm3'], pi**2 * (p['Bore']+h) * (h/2)**2, rel_tol=.0001)


def generate(slug, design):
    folder = ROOT / ('rotary' if design is rotary else 'static') / slug
    path = folder / 'item.yml'
    header = path.read_text().partition('\nvariants:')[0].rstrip()
    lines = [header, 'variants:']
    for i,(params, entry) in enumerate(sizes(slug)):
        steps = [command('parameters.add', name=k, expression=mm(v), favorite=True) for k,v in params.items()]
        with tempfile.TemporaryDirectory() as tmp:
            model = build(Path(tmp), slug+'-'+entry['id'], {'commands': steps + design()})
            check(model, params, slug)
            check(model, params, slug, .2)
            target = folder / ('variants/'+entry['id']+'.sc' if i else 'model.sc')
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(model, target)
        lines.append('  - id: '+entry.pop('id'))
        lines.extend('    '+field+': '+json.dumps(values,ensure_ascii=False) for field,values in entry.items())
    path.write_text('\n'.join(lines)+'\n')
    print(slug, i+1, 'checked', flush=True)


if __name__ == '__main__':
    for key, design in [('o-ring', ring), ('copper-sealing-washer', washer), ('rotary-shaft-seal', rotary)]:
        generate(key, design)

"""Build straight-tooth sectors with the ends in the tooth gaps."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run, spur_blank


def sector(module, teeth, arc):
    assert teeth % 4 == 0 and arc in (90, 180)
    p = Part(Module=module, PitchDiameter=f'Module * {teeth}', FaceWidth=8, Bore=8,
             HubDiameter='Bore + 8 mm', HubHeight=4,
             RootDiameter='PitchDiameter - 2.5 * Module',
             BoltCircle='(RootDiameter + HubDiameter) / 2',
             WindowDiameter='(RootDiameter - HubDiameter) / 4')
    spur_blank(p, 'Sector gear', 'Sector', teeth, module, 8)
    p.add('solid.move', name='Align tooth gaps to cut planes', bodies=['Sector'], angle=180/teeth)
    p.add('solid.box', name='Half wheel', operation='cut',
          corner=['-PitchDiameter', '-PitchDiameter', -1], length='PitchDiameter * 2',
          width='PitchDiameter', height='FaceWidth + 2 mm')
    if arc == 90:
        p.add('solid.box', name='Quarter wheel', operation='cut',
              corner=['-PitchDiameter', -1, -1], length='PitchDiameter',
              width='PitchDiameter + 2 mm', height='FaceWidth + 2 mm')
    p.cylinder('Pivot boss', 'HubDiameter', 'FaceWidth + HubHeight', op='join')
    p.bore('FaceWidth + HubHeight')
    p.chamfer('Shaft lead-ins', [(8, 0), (8, 12), (16, 12)], '.35 mm')
    for angle in range(25, arc, 45):
        direction = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        coords = [f'BoltCircle * {v/2:.10f}' for v in direction]
        p.add('solid.cylinder', name=f'Web opening {angle}', operation='cut',
              diameter='WindowDiameter', base=[*coords, -1], height='FaceWidth + 2 mm')
    p.finish('Sector', STEEL)
    p.add('component.activate', component='root')
    return p


def check(path, module, teeth, arc):
    for delta in (0, .1):
        args = ['--param', f'Module={module+delta:g} mm', '--param', f'FaceWidth={8+delta:g} mm']
        result = json.loads(subprocess.check_output([CLI, 'eval', path, *args]))
        body, = result['bodies']
        assert body['closed'] and body['material'] == 'Steel'
        assert not any(step['error'] or step['warning'] for step in result['timeline'])
        assert abs(body['bbox']['max'][2] - (12 + delta)) < .001
        faces, = run([{'command': 'model.faces', 'params': {'body': 'Sector'}}], '--in', path, *args)
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        radii = [c['radius'] for c in cylinders if math.hypot(*c['origin'][:2]) < .001]
        assert any(abs(r - 4) < .001 for r in radii)
        tip = (module+delta)*(teeth+2)/2
        # The native generator caps each tooth with a short straight chord.
        caps = [f for f in faces['faces'] if f['surface_type'] == 'plane'
                and abs(math.hypot(*f['centroid'][:2]) - tip) < .02]
        assert len(caps) == teeth*arc//360
        assert sum(f['surface_type'] == 'spline' for f in faces['faces']) == 2*len(caps)
        assert sum(math.hypot(*c['origin'][:2]) > .1 for c in cylinders) == arc//45


def generate():
    root = ROOT/'gears/sector-gear'
    item = root/'item.yml'
    lines = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module in (2, 1.5):
        for teeth in (32, 40):
            for arc in (90, 180):
                key = f'm{module:g}-z{teeth}-a{arc}'.replace('.', '-')
                target = root/('model.sc' if len(lines) == 2 else f'variants/{key}.sc')
                with tempfile.TemporaryDirectory() as tmp:
                    raw = Path(tmp)/f'Sector gear {key}.sc'
                    model = Path(tmp)/'compact.sc'
                    run(sector(module, teeth, arc).steps, '--save', raw)
                    compact_model(raw, model)
                    check(model, module, teeth, arc)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(model, target)
                print('Checked', key, flush=True)
                lines += [
                    f'  - id: {key}',
                    f'    options: {{Module: {module:g} mm, Full wheel teeth: "{teeth}", Sector angle: {arc}°}}',
                    '    specs:',
                    f'      Sector teeth: {teeth*arc//360}',
                    f'      Pitch diameter: {module*teeth:g} mm',
                    f'      Tip radius: {module*(teeth+2)/2:g} mm',
                    '      Pressure angle: 20°',
                    '      Face width: 8 mm',
                    '      Material: Steel',
                    '    seat: {Shaft diameter: 8 mm, Hub diameter: 16 mm, Overall height: 12 mm}',
                ]
    item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    generate()

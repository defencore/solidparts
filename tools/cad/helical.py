"""Generate editable helical gears and verify them with SolidCraft's Edit Gear command."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from motion import CLI, ROOT, STEEL, Part, compact_model, run

FAMILIES = {'helical-gear': 25, 'herringbone-gear': 30}
FLANK_POINTS = 10


def build(name, gears):
    """Keep the native gear record so Edit Gear can regenerate the entire component."""
    p = Part()
    p.add('gear.insert', name=name, **gears)
    p.add('component.activate', component=name)
    # The generated outline has one root and one tip vertex plus both flanks per tooth.
    count = gears['teeth'] * (2 * FLANK_POINTS + 2)
    p.add('sketch.constraint.fix', sketch='Sketch1', fixed=True,
          entities=[f'p{i + 1}' for i in range(count)])
    p.add('sketch.constraint.fix', sketch='Sketch2', fixed=True, entities=['l1.end'])
    p.add('sketch.constraint.fix', sketch='Sketch3', fixed=True, entities=['c1'])
    p.add('browser.visibility', items=['Sketch1', 'Sketch2', 'Sketch3'], visible=False)
    names = {'Sketch1': 'Involute outline', 'Sketch2': 'Axial path', 'Sweep1': 'Helical teeth',
             'Sketch3': 'Shaft profile', 'Extrude1': 'Through bore'}
    if gears['double_helical']:
        names['Mirror1'] = 'Opposite tooth row'
    for original, label in names.items():
        p.add('timeline.rename', feature=original, name=label)
    p.add('body.rename', body='Body1', name='Wheel')
    p.finish('Wheel', '#929fae' if gears['double_helical'] else STEEL)
    p.add('component.activate', component='root')
    return p.steps


def check(model, gear, edited=False):
    with zipfile.ZipFile(model) as archive:
        doc = json.loads(archive.read('document.json'))
    saved, = doc['gears'].values()
    assert all(saved.get(key, False) == value for key, value in gear.items()), saved
    pitch = gear['teeth'] * gear['module']
    width = gear['face_width']
    rows = 2 if gear['double_helical'] else 1
    sweep, = (f for f in doc['features'] if f['type'] == 'sweep')
    angle = math.degrees(2 * width * math.tan(math.radians(gear['helix_angle'])) / (pitch * rows))
    assert math.isclose(float(sweep['twist'].split()[0]), angle)
    assert sum(f['type'] == 'mirror' for f in doc['features']) == rows - 1

    report = json.loads(subprocess.check_output([CLI, 'eval', model]))
    assert not any(f['error'] or f['warning'] for f in report['timeline'])
    body, = report['bodies']
    assert body['closed'] and body['volume_mm3'] > 0
    assert body['face_types']['other'] == gear['teeth'] * 4 * rows
    if not edited:
        assert body['material'] == 'Steel'
        assert all(s['dof'] == 0 and not s['visible'] for s in report['sketches'])
    tip = pitch / 2 + gear['module']
    expected = [-tip, -tip, 0, tip, tip, width]
    bounds = body['bbox']['min'] + body['bbox']['max']
    assert all(abs(a-b) < .002 for a, b in zip(bounds, expected, strict=True)), bounds

    faces, = run([{'command': 'model.faces', 'params': {'body': body['name']}}], '--in', model)
    bore, = (f['cylinder'] for f in faces['faces'] if 'cylinder' in f)
    assert abs(2 * bore['radius'] - gear['bore_diameter']) < .001
    assert math.hypot(*bore['origin'][:2]) < .001 and abs(bore['axis'][2]) > .999


def generate(path, name, gear):
    with tempfile.TemporaryDirectory() as tmp:
        original = Path(tmp) / f'{name} Z{gear["teeth"]}.sc'
        compact = Path(tmp) / 'compact.sc'
        edited = Path(tmp) / 'edited.sc'
        run(build(name, gear), '--save', original)
        compact_model(original, compact)
        check(compact, gear)
        # Change the tooth count and reverse the helix as well as resizing the blank.
        changes = dict(teeth=gear['teeth'] + 4, module=gear['module'] + .25,
                       helix_angle=-gear['helix_angle'], face_width=gear['face_width'] + 1,
                       bore_diameter=gear['bore_diameter'] + 1)
        run([{'command': 'gear.edit', 'params': {'component': name, **changes}}],
            '--in', compact, '--save', edited)
        check(edited, gear | changes, edited=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(compact, path)
    print(f'Checked {path.relative_to(ROOT)}', flush=True)


def family(slug):
    folder = ROOT / 'gears' / slug
    item = folder / 'item.yml'
    name = slug.replace('-', ' ').capitalize()
    double = slug == 'herringbone-gear'
    angle = FAMILIES[slug]
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    for module, bore in [(2, 12), (1.5, 10)]:
        width = module * (10 if double else 8)
        for teeth in (20, 28):
            for sign, hand in [(1, 'Right'), (-1, 'Left')]:
                code = f'm{module:g}-z{teeth}-{hand.lower()}'.replace('.', 'p')
                gear = dict(module=module, teeth=teeth, pressure_angle=20, face_width=width,
                            bore_diameter=bore, helix_angle=angle * sign, double_helical=double,
                            flank_points=FLANK_POINTS, backlash=module * .02)
                path = 'model.sc' if len(rows) == 2 else f'variants/{code}.sc'
                generate(folder / path, name, gear)
                direction = 'Starting hand' if double else 'Hand'
                options = {'Module': f'{module:g} mm', 'Teeth': f'"{teeth}"', direction: hand}
                specs = {'Pitch diameter': f'{module * teeth:g} mm',
                         'Tip diameter': f'{module * (teeth + 2):g} mm',
                         'Face width': f'{width:g} mm', 'Helix angle': f'{angle}°',
                         'Pressure angle': '20°', 'Material': 'Steel'}
                seat = {'Shaft diameter': f'{bore} mm', 'Bore type': 'Plain'}
                if double:
                    seat['Midplane from base'] = f'{width / 2:g} mm'
                rows.append(f'  - id: {code}')
                for key, values in [('options', options), ('specs', specs), ('seat', seat)]:
                    rows.append(f'    {key}:')
                    rows.extend(f'      {k}: {v}' for k, v in values.items())
    item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    args = parser.parse_args()
    for item in [args.item] if args.item else FAMILIES:
        family(item)

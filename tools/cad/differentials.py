"""Build open bevel differential assemblies with an editable carrier and output split."""
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from bearing_series import activate, template
from cone_drives import blank, cut
from motion import ROOT, STEEL, Part, run

FAMILIES = {'two-pinion-differential': 2, 'four-pinion-differential': 4}
SIZES = {f'M{m:g}': dict(Module=m, FaceWidth=m*4, SideBore=m*6, PinBore=m*3)
         for m in (2, 1, 1.5)}
SIDE, PIN = 24, 16
ANGLES = {
    'CarrierAngle': 'Rotation of the carrier and both outputs about Z.',
    'SplitAngle': 'Output offset from the carrier. The two sides receive opposite offsets.',
}


def carrier(p, count):
    p.cylinder('Drive flange', 'Module * 36', 'Module * 5', '-Module * 2.5', body_name='Carrier')
    p.cylinder('Flange opening', 'Module * 31', 'Module * 7', '-Module * 3.5', 'cut', targets=['Carrier'])
    radius = 16.75 / math.sqrt(2)
    p.add('solid.cylinder', name='Mounting hole', diameter='Module * 1.2', height='Module * 7',
          base=[f'{radius} * Module', f'{radius} * Module', '-Module * 3.5'],
          operation='cut', targets=['Carrier'])
    p.add('solid.pattern.circular', name='Mounting bolt circle', features=['Mounting hole'], axis='Z', count=4)
    for index, axis in enumerate('XY'[:count//2]):
        base = [0, 0, 0]
        base[index] = '-17 * Module'
        p.add('solid.cylinder', name=axis+' cross pin', axis=axis, base=base, height='34 * Module',
              diameter='PinBore - 0.08 * Module', operation='join', targets=['Carrier'])


def differential(count):
    distance = math.hypot(PIN, SIDE)/2
    p = Part(**SIZES['M2'], HubLength='Module * 2', ConeDistance=f'Module * {distance}',
             Chamfer='Module * 0.15', ToeFactor='(ConeDistance - FaceWidth) / ConeDistance',
             ToeModule='Module * ToeFactor')
    for key, note in ANGLES.items():
        p.add('parameters.add', name=key, unit='deg', expression='0 deg', comment=note)
    for name, teeth, mate in [('Side', SIDE, PIN), ('Pin', PIN, SIDE)]:
        angle = math.atan(teeth / mate)
        blank(p, name, angle)
        cut(p, name, teeth, angle, 0, distance, 4)

    # Flipping the phased output about X reverses its rotation as viewed from +Z.
    p.add('solid.move', name='Side phase', bodies=['Side'], axis=[0, 0, 1], angle='SplitAngle')
    p.add('solid.move', name='Opposite output', bodies=['Side'], copy=True,
          axis=[1, 0, 0], angle='180 deg', body_name='Opposite')
    p.add('solid.move', name='Pinion axis', bodies=['Pin'], axis=[0, 1, 0], angle='90 deg')
    p.add('solid.move', name='Mesh phase', bodies=['Pin'], axis=[1, 0, 0],
          angle=f'180 deg + 180 deg / {PIN} - SplitAngle * {SIDE} / {PIN}')
    # Each pinion is spaced by a whole number of teeth on either output.
    assert SIDE % count == 0 and PIN % 2 == 0
    pins = ['Pin']
    for i in range(1, count):
        name = f'Pin{i+1}'
        p.add('solid.move', name=f'Index pinion {i+1}', bodies=['Pin'], copy=True,
              axis=[0, 0, 1], angle=f'{i*360//count} deg', body_name=name)
        pins.append(name)
    carrier(p, count)
    outputs = ['Side', 'Opposite']
    p.add('solid.move', name='Carrier rotation', bodies=outputs + pins + ['Carrier'],
          axis=[0, 0, 1], angle='CarrierAngle')
    p.finish(outputs, STEEL)
    p.finish(pins, '#ca995a')
    p.finish('Carrier', '#728aa5')
    return p


def verify(path, key, count):
    dims = SIZES[key]
    m = dims['Module']
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    for name in ('Side', 'Pin'):
        p.add('model.faces', body=name)
    p.add('inspect.interference')
    if key == 'M2':
        # Sample the mesh through one tooth pitch, including rotated and edited states.
        for step in range(1, 8):
            p.add('parameters.change', changes={'SplitAngle': f'{360 / SIDE * step / 8} deg',
                                                'CarrierAngle': f'{step * 11} deg'})
            p.add('inspect.interference')
        p.add('config.activate', row='M1', refuse_failures=True)
        p.add('parameters.change', changes={'SideBore': '6.5 mm', 'PinBore': '3.2 mm', 'FaceWidth': '3.8 mm',
                                            'Module': '1.05 mm', 'SplitAngle': '-24 deg'})
        p.add('inspect.interference')
    table, report, output, pin, *checks = run(p.steps, '--in', path)
    assert table['active'] == key and table['matches'] and len(table['rows']) == len(SIZES)
    assert all(not check.get('errors') for check in checks)
    bodies = {b['name']: b for b in report['bodies']}
    assert len(bodies) == count + 3
    for name, body in bodies.items():
        assert body['closed'] and body['material'] == 'Steel'
        if name != 'Carrier':
            teeth = PIN if name.startswith('Pin') else SIDE
            assert body['face_types']['cone'] == teeth + 5
    assert abs(bodies['Carrier']['bbox']['max'][0] - 18*m) < .001
    for faces, name, axis in [(output, 'Side', 2), (pin, 'Pin', 0)]:
        walls = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        bore = dims[name+'Bore']
        assert {round(2*w['radius'], 5) for w in walls} == {bore, round(bore + 3.2*m, 5)}
        assert all(abs(w['axis'][axis]) > .999 for w in walls)


def generate(slug, count):
    folder = ROOT / 'differentials' / slug
    (folder / 'variants').mkdir(parents=True, exist_ok=True)
    item = folder / 'item.yml'
    rows = [item.read_text().split('\nvariants:\n')[0].rstrip(), 'variants:']
    with TemporaryDirectory() as tmp:
        model = template(differential(count), f'{count}-pinion bevel differential', SIZES, Path(tmp))
        model['favorites'].extend(ANGLES)
        for key, dims in SIZES.items():
            code = key.lower().replace('.', '-')
            filename = 'model.sc' if key == 'M2' else f'variants/{code}.sc'
            checked = Path(tmp) / 'size.sc'
            activate(model, key, dims, checked)
            verify(checked, key, count)
            (folder / filename).write_bytes(checked.read_bytes())
            print('Checked', slug, key, flush=True)
            m = dims['Module']
            rows.append(f"""  - id: {code}
    options:
      Module: {m:g} mm
    specs:
      Side teeth: "{SIDE}"
      Pinion teeth: "{PIN}"
      Pinions: "{count}"
      Side pitch diameter: {SIDE*m:g} mm
      Pinion pitch diameter: {PIN*m:g} mm
      Face width: {dims['FaceWidth']:g} mm
      Pressure angle: 20°
      Material: Steel
    seat:
      Side bore: {dims['SideBore']:g} mm
      Pin bore: {dims['PinBore']:g} mm
      Carrier diameter: {36*m:g} mm
      Bolt circle: {33.5*m:g} mm
      Mounting holes: 4 × Ø{1.2*m:g} mm""")
    item.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    for slug, count in FAMILIES.items():
        generate(slug, count)

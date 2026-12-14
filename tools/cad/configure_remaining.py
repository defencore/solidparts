"""Add native SolidCraft sizing tables to the right-angle, ring and rack drives.

Run after the source generators and drive_widths.py. Each active row retains
the original catalog dimensions. Additional rows resize one tooth topology.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[2] / 'catalog/motion/gear-drives'
MODULES = (1, 1.25, 1.5, 1.75, 2, 2.5, 3)
CONES = ('bevel-gear-pair', 'spiral-bevel-gear-pair', 'hypoid-gear-pair')
MITER, WORM, RING, RACK = 'miter-gear-pair', 'worm-gear-drive', 'internal-gear-pair', 'rack-and-pinion'
FAMILIES = (*CONES, MITER, WORM, RING, RACK)


def controls(item):
    common = {'Module': 'Pitch scale in mm. The configuration rows also resize the shaft seats.',
              'FaceWidth': 'Working width along the pitch cone. Stay below one third of the cone distance.'}
    if item in CONES:
        if item == 'hypoid-gear-pair':
            common.update(Module='Mean normal module. Shaft offset and both pitch diameters follow this size.',
                          FaceWidth='Working width along the spiral. Use 3 to 4 times the module.')
        elif item == 'spiral-bevel-gear-pair':
            common['FaceWidth'] = 'Keep the same width to module ratio to retain the nominal spiral angle.'
        common.update(DriverBore='Pinion shaft diameter on the Z axis.',
                      DrivenBore='Output shaft diameter on the X axis.',
                      HubLength='Length of both hubs beyond their gear faces.')
    elif item == MITER:
        common.update(Teeth='Whole teeth on each wheel. Use 20 to 25 for the matched 1:1 pair.',
                      Bore='Shaft diameter on both wheels.', HubLength='Extension of both hubs.')
    elif item == WORM:
        common.update(Module='Axial worm module. Sets lead, wheel pitch diameter and shaft spacing.',
                      FaceWidth='Wheel width. Use 4 to 5 times the module. Twist and wheel phase follow.',
                      Bore='Through bore in the driven wheel.', HubLength='Wheel hub extension.',
                      Journal='Worm journal diameter. Stay below the root diameter of 7.5 modules.',
                      JournalLength='Journal length at each end of the worm.')
    elif item == RING:
        common.update(FaceWidth='Axial width of both the annulus and the pinion.',
                      Bore='Input pinion shaft diameter.', Rim='Ring thickness beyond the tooth roots.',
                      BoltHole='Diameter of the six flange holes. Leave stock on both sides of each hole.')
    elif item == RACK:
        common.update(FaceWidth='Axial width of the pinion and rack.',
                      ToothPairs='Whole number of tooth pairs. One pair adds two rack pitches.',
                      Bore='Pinion shaft diameter. Leave clearance to the web openings.',
                      BackHeight='Distance from the rack roots to the mounting face.',
                      MountBore='Diameter of the four mounting holes in the rack back.')
    return common


def rows(item, params):
    # Formula cells preserve the proportions if the user edits Module again.
    for module in MODULES:
        base = dict(Module=f'{module:g} mm')
        label = f'm{module:g} · '
        if item in CONES:
            widths = (3, 4)
            if item == 'spiral-bevel-gear-pair':
                # The original profile planes have fixed angular stations.
                widths = (float(params['FaceWidth']['expr']) / float(params['Module']['expr']),)
            for width in widths:
                yield label + f'{module*width:g} mm face', dict(
                    **base, FaceWidth=f'{width:g} * Module', DriverBore='4 * Module',
                    DrivenBore='6 * Module', HubLength='2 * Module')
        elif item == MITER:
            for teeth in range(20, 26):
                yield label + f'{teeth} teeth', dict(**base, Teeth=str(teeth),
                    FaceWidth='4 * Module', Bore='5 * Module', HubLength='2 * Module')
        elif item == WORM:
            for width in (4, 5):
                yield label + f'{module*width:g} mm face', dict(
                    **base, FaceWidth=f'{width} * Module', Bore='5 * Module',
                    Journal='5 * Module', JournalLength='4 * Module', HubLength='2 * Module')
        elif item == RING:
            for width in (6, 8):
                yield label + f'{module*width:g} mm face', dict(
                    **base, FaceWidth=f'{width} * Module', Bore='6 * Module',
                    Rim='6 * Module', BoltHole='3.3 * Module', EdgeBreak='0.35 * Module')
        elif item == RACK:
            for pairs in (12, 14, 20, 30):
                yield label + f'{pairs*2} rack teeth', dict(
                    **base, ToothPairs=str(pairs), FaceWidth='5 * Module', Bore='5 * Module',
                    BackHeight='5 * Module', MountBore='2.2 * Module')


def independent_wheel_width(doc):
    # The native helix follows a fixed sketch path. Adjust its twist before
    # scaling XY by the new pitch and Z by the new face width. Counter-rotate
    # by half the change in twist to keep the central tooth gap under the worm.
    scale, = (f for f in doc['features'] if f['type'] == 'scale')
    if 'factors' in scale:
        assert scale['name'] == 'Scale wheel pitch and face width'
        return
    sweep, = (f for f in doc['features'] if f['type'] == 'sweep')
    joint, = (j for j in doc['assembly']['joints'] if j['name'] == 'Output')
    width = doc['gears'][str(sweep['component'])]['face_width']
    twist = sweep['twist']
    ratio = '(FaceWidth / (Module * 5))'
    sweep['twist'] = f'({twist}) * {ratio}'
    joint['exprs']['angle'] = f"{joint['angle']} rad - ({twist}) * ({ratio} - 1) / 2"
    occupied = [int(name[1:]) for f in doc['features'] for name in f.get('param_names', [])]
    start = max(occupied) + 1
    scale['param_names'].extend(f'd{i}' for i in range(start, start+3))
    scale['factors'] = [scale['factor'], scale['factor'], f'FaceWidth / {width:g} mm']
    scale.update(factor='1', name='Scale wheel pitch and face width')


def configure(doc, item, key):
    assert doc['format'] == 'solidcraft/90'
    params = {p['name']: p for p in doc['params']}
    if item == WORM:
        independent_wheel_width(doc)
    favorites = controls(item)
    if item in CONES or item == MITER:
        favorites['DriveAngle'] = 'Input angle in degrees. The driven wheel follows at the matched ratio.'
    doc['favorites'] = list(favorites)
    for name, comment in favorites.items():
        params[name]['comment'] = comment

    variants = list(rows(item, params))
    columns = list(variants[0][1])
    original = {name: params[name]['expr'] for name in columns}
    active = 'Catalog size'
    if 'configs' in doc:
        previous = doc['configs']['rows']
        assert previous[0]['name'] == active and previous[-1]['id'] + 1 == doc['next_id']
        doc['next_id'] = previous[0]['id']
    table, identities = [], {}
    for label, values in [(active, original), *variants]:
        assert values.keys() == original.keys()
        index = doc['next_id']
        doc['next_id'] += 1
        table.append(dict(id=index, name=label, cells=[values[name] for name in columns]))
        identity = hashlib.sha256(f'{key}/{label}'.encode()).digest()[:6]
        identities[str(index)] = int.from_bytes(identity, 'big')
    doc['configs'] = dict(active=active, columns=[{'param': name} for name in columns],
                          rows=table, row_identities=identities)


def configured(path, item):
    target = io.BytesIO()
    with zipfile.ZipFile(path) as source, zipfile.ZipFile(target, 'w') as output:
        for name in source.namelist():
            data = source.read(name)
            if name == 'document.json':
                doc = json.loads(data)
                configure(doc, item, f'{item}/{path.name}')
                data = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
            output.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return target.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    selected = parser.parse_args().item
    files = {path: configured(path, item) for item in ([selected] if selected else FAMILIES)
             for path in sorted((ROOT/item).rglob('*.sc'))}
    for path, data in files.items():
        if path.read_bytes() != data:
            path.write_bytes(data)
    print(f'Configured {len(files)} native files.')

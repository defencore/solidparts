"""Link T8 arm geometry to catalog parts. Run without arguments to build the .sc files."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from configure_pairs import read, write

CATALOG = Path(__file__).resolve().parents[2] / 'catalog'

# The case is fixed to the preceding stage. Its hub turns with the next one.
PARTS = {
    'foot': ('t8-rail-plate', 'Bracket'),
    'case': ('t8-rotary-module', 'Base case'),
    'hub': ('t8-rotary-module', 'S1 hub'),
    'elbow': ('t8-light-elbow', 'Bracket'),
    'tube': ('t8-index-tube', 'Tube'),
    'mount': ('t8-output-adapter', 'Adapter'),
    'saddle': ('t8-housing-adapter', 'Adapter'),
}


def template(root, link, stock):
    item, label = PARTS[link['body'].split()[-1]]
    sizes = {'150': 'model.sc', '300': 'variants/300.sc'} if label == 'Tube' else {'default': 'model.sc'}
    if link['item'] != item or link['label'] != label or link['variant'] not in sizes:
        raise ValueError(f'Unknown T8 part or size: {link}')
    path = root / 'robotics/parts/module-parts' / item / sizes[link['variant']]
    if path not in stock:
        stock[path] = read(path)
    source = stock[path]
    labels = {'Base case', 'S1 hub'} if item == 't8-rotary-module' else {label}
    if source['units'] != 'mm' or source.get('links') or set(source['materials']) != labels:
        raise ValueError(f'Unexpected stock structure for {item}')
    # The standalone actuator has its own base placement. Each arm places it
    # independently. Tubes use the stock OD and bore without the index drills.
    features = []
    for f in source['features']:
        if f['type'] == 'move' and f.get('bodies') == ['Base case'] and f['translate'] == ['0', '0', '-48']:
            continue
        if f['type'] not in ('box', 'cylinder') or f['suppressed']:
            raise ValueError(f'Unsupported {item} feature: {f["name"]}')
        if f.get('body_names') != [label] and f.get('participants') != [label]:
            continue
        if label == 'Tube' and f['name'].startswith('Tube index '):
            continue
        features.append(f)
    if [[f['type'], f['operation']] for f in features] != link['steps']:
        raise ValueError(f'{item} changed feature layout. Rebuild the arm with robot_modules.py.')
    return source, features


def resolve(root, archive, sources=None):
    if sources is None:
        sources = {}
    with ZipFile(BytesIO(archive)) as z:
        doc = json.loads(z.read('module.json'))
    if doc.pop('schema') != 'solidparts/t8-1':
        raise ValueError('Unknown T8 link format')
    doc['materials'] = {}
    doc['appearances'] = {'bodies': {}}
    params = {p['name']: p for p in doc['params']}
    dimensions = {}
    features = doc['features'] = []
    for link in doc.pop('placements'):
        if link.get('type') == 'move':
            features.append(link)
            continue
        stock, shape = template(root, link, sources)
        for param in stock['params']:
            if param['unit'] == 'mm':
                key, expr = param['name'], param['expr']
                if dimensions.setdefault(key, expr) != expr:
                    raise ValueError(f'T8 components disagree on {key}')
                params[key]['expr'] = expr
        name, label = link['body'], link['label']
        doc['materials'][name] = stock['materials'][label]
        doc['appearances']['bodies'][name] = stock['appearances']['bodies'][label]
        parameter = link['parameter']
        for index, f in enumerate(shape):
            feature = dict(f, id=link['id'] + index)
            feature.pop('component', None)
            if link['component'] is not None:
                feature['component'] = link['component']
            if f['name'] == label or f['name'].startswith(label + ' '):
                feature['name'] = name + f['name'][len(label):]
            for key in ('body_names', 'requested_body_names', 'participants'):
                if key in f:
                    feature[key] = [name]
            end = parameter + len(f['param_names'])
            feature['param_names'] = [f'd{i}' for i in range(parameter, end)]
            parameter = end
            features.append(feature)
    output = BytesIO()
    write(output, doc)
    return output.getvalue()


def linked_source(root, model):
    """Compress only when resolving the references reproduces the entire native archive."""
    doc = read(BytesIO(model))
    doc.pop('materials')
    doc.pop('appearances')
    doc['schema'] = 'solidparts/t8-1'
    placements = doc['placements'] = []
    for f in doc.pop('features'):
        if f['type'] == 'move':
            placements.append(f)
            continue
        if f['operation'] == 'new_body':
            name, = f['body_names']
            item, label = PARTS[name.split()[-1]]
            variant = f['height'] if label == 'Tube' else 'default'
            placements.append(dict(item=item, variant=variant, label=label, body=name,
                                   component=f.get('component'), id=f['id'],
                                   parameter=int(f['param_names'][0][1:]), steps=[]))
        placements[-1]['steps'].append([f['type'], f['operation']])
    output = BytesIO()
    with ZipFile(output, 'w') as z:
        z.writestr(ZipInfo('module.json'), json.dumps(doc, sort_keys=True, separators=(',', ':')),
                   compress_type=ZIP_DEFLATED, compresslevel=9)
    archive = output.getvalue()
    if resolve(root, archive) != model:
        raise ValueError(f'{doc["name"]} differs from its catalog parts. Refusing to save lossy links.')
    return archive


def save_module(folder, model):
    from linked_models import materialize
    archive = linked_source(CATALOG, model)
    materialize(folder / 'model.sc', sha256(model).hexdigest(), lambda path: path.write_bytes(model))
    (folder / 'module.links').write_bytes(archive)


def prepare_modules(root, materialize):
    # Share each source across arms, but reload it on the next build.
    sources = {}
    for source in sorted((root / 'robotics/modules').glob('*/module.links')):
        model = resolve(root, source.read_bytes(), sources)
        materialize(source.with_name('model.sc'), sha256(model).hexdigest(),
                    lambda path, data=model: path.write_bytes(data))


def check(target, fingerprint, build):
    if not target.exists() or sha256(target.read_bytes()).hexdigest() != fingerprint:
        raise ValueError(f'{target} missing or stale. Run python3 tools/cad/module_links.py')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify existing .sc files without writing')
    args = parser.parse_args()
    if args.check:
        prepare_modules(CATALOG, check)
    else:
        from linked_models import materialize
        prepare_modules(CATALOG, materialize)

"""Combine the catalog's checked wheel profiles in native SolidCraft 0.63 configurations.

Run after regenerating the individual source files for a family. The raw gear
records hold one fixed tooth count. Configuration rules instead select among
the exact generated profile features, with shaft spacing, phase and transmission
ratio driven by the same parameter. Every archive opens at its original size.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import zipfile

from motion import ROOT, Part, run

DRIVES = ('spur-gear-pair', 'compound-gear-train', 'helical-gear-pair', 'herringbone-gear-pair')
WHEELS = ('spur-gear', 'helical-gear', 'herringbone-gear')


def read(path):
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read('document.json'))


def write(path, doc):
    with zipfile.ZipFile(path, 'w') as archive:
        for entry, value in [('document.json', doc), ('container.json', {'format':'solidcraft-container/1'})]:
            archive.writestr(zipfile.ZipInfo(entry), json.dumps(value, separators=(',', ':'), sort_keys=True),
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def size(doc, item):
    params = {p['name']:p['expr'] for p in doc.get('params', [])}
    wheel = doc['gears'][str(doc['components'][-1]['id'])]
    count = wheel['teeth']
    dims = {'Module': f"{wheel['module']:g} mm"}
    if item in DRIVES:
        dims['Ratio'] = f"{count/(10 if item == 'compound-gear-train' else 20):g}"
        for k in ('FaceWidth','InputBore','MiddleBore','OutputBore','HelixAngle'):
            if k in params:
                dims[k] = params[k]
    else:
        dims['Teeth'] = str(count)
        dims['FaceWidth'] = f"{wheel['face_width']:g} mm"
        dims['Bore'] = params['Bore'] + ' mm' if item == 'spur-gear' else f"{wheel['bore_diameter']:g} mm"
        if 'helix_angle' in wheel:
            dims['HelixAngle'] = f"{wheel['helix_angle']:g} deg"
    return dims


class Configurator:
    def __init__(self, item, sources, path):
        self.item = item
        self.drive = item in DRIVES
        self.helical = item.startswith(('helical','herringbone'))
        self.selector = 'Ratio' if self.drive else 'Teeth'
        self.doc = deepcopy(sources[path])
        self.dims = size(self.doc, item)
        self.source_component = self.doc['components'][-1]['id']
        self.profiles = {}
        self.rows = []
        for file, document in sources.items():
            dims = size(document, item)
            self.rows.append((file, dims))
            if all(dims[k] == self.dims[k] for k in dims if k != self.selector):
                self.profiles[dims[self.selector]] = document
        self.rules = []
        self.params = {p['name']:p for p in self.doc.setdefault('params', [])}
        ids = [n for f in self.doc['features'] for n in f.get('param_names', [])]
        self.last_param = max(int(n[1:]) for n in [*ids,*self.params] if n.startswith('d') and n[1:].isdigit())

    def uid(self):
        n = self.doc['next_id']
        self.doc['next_id'] += 1
        return n

    def dimension(self):
        self.last_param += 1
        return f'd{self.last_param}'

    def param(self, name, value, unit='mm'):
        if name not in self.params:
            p = dict(name=name, unit=unit, model=False)
            self.doc['params'].append(p)
            self.params[name] = p
        self.params[name]['expr'] = value

    def alternate(self, features, value, active):
        # Feature references and model dimensions are local to each copied
        # profile. All profiles create the same body, one at a time.
        features = deepcopy(features)
        if not active:
            numbers = {f['id']: self.uid() for f in features}
            for f in features:
                f['id'] = numbers[f['id']]
                for key in ('sketch', 'path_sketch'):
                    if isinstance(f.get(key), int):
                        f[key] = numbers[f[key]]
                if 'param_names' in f:
                    f['param_names'] = [self.dimension() for _ in f['param_names']]
                if f['type'] == 'sketch':
                    if 'visibility' in self.doc:
                        self.doc['visibility']['hidden_sketches'].append(f['id'])
                    for constraint in f['sketch'].get('constraints', []):
                        if 'param' in constraint:
                            p = self.params[constraint['param']].copy()
                            p['name'] = constraint['param'] = self.dimension()
                            self.doc['params'].append(p)
                            self.params[p['name']] = p
        for f in features:
            f['name'] += f' ({self.selector} {value})'
            f['suppressed'] = not active
            for op, flag in [('eq', False), ('ne', True)]:
                self.rules.append(dict(id=f"F{f['id']}-{op}", name=('Hide ' if flag else 'Use ') + f['name'],
                    enabled=True, length_unit='mm',
                    condition=dict(type='parameter', parameter=self.selector, operator=op, expression=value),
                    effect=dict(type='drive_suppression', feature=f['id'], value=flag)))
        return features

    def scale(self, component, name, width=None):
        xy = 'Module / ' + self.dims['Module']
        scale = dict(type='scale', factor=xy, origin=[0.,0.,0.], id=self.uid(), component=component,
                     name='Size ' + name, bodies=[name], suppressed=False,
                     param_names=[self.dimension() for _ in range(4 if width else 1)])
        if width:
            scale.update(factor='1', factors=[xy, xy, width])
        return scale

    def add_profiles(self):
        count = 3 if self.helical else (4 if self.drive else 2)
        original = self.doc['features']
        first = next(i for i,f in enumerate(original) if f['component'] == self.source_component)
        branches = []
        for value, source in self.profiles.items():
            block = self.alternate(source['features'][first:first+count], value, value == self.dims[self.selector])
            if not self.drive and self.helical:
                divisor = 'Teeth' if self.item == 'herringbone-gear' else '(Teeth / 2)'
                block[-1]['twist'] = f'FaceWidth / (Module * {divisor}) * tan(HelixAngle) * 1 rad'
            branches.extend(block)
        self.doc['features'] = original[:first] + branches + original[first+count:]
        # Edit Gear would overwrite the configured timeline with the initial
        # fixed profile. The native parameter panel now owns these dimensions.
        self.doc.pop('gears')

    def pair(self):
        compound = self.item == 'compound-gear-train'
        self.param('OutputTeeth', 'Ratio * 10' if compound else 'Ratio * 20', '')
        self.param('SecondCenter' if compound else 'CenterDistance', 'Module * (20 + OutputTeeth) / 2')
        if compound:
            self.param('FirstCenter', 'Module * 30')
            self.param('MiddleWindow', 'Module * 6.8')
        assembly = self.doc['assembly']
        assembly['joints'][-1]['exprs']['angle'] = '180 deg / OutputTeeth'
        assembly['links'][-1]['coupling'].update(ra='Module * 10', rb='Module * OutputTeeth / 2')
        if not self.helical:
            self.param('OutputWindow', 'Module * OutputTeeth * 0.17')
            # Use a uniform scale to retain analytic cylinders. Compensate
            # for face widths and shaft bores that stay independent of pitch.
            divisor = ' / (Module / ' + self.dims['Module'] + ')'
            for f in self.doc['features']:
                if f['type'] == 'extrude':
                    f['extent']['distance'] += divisor
            for p in self.doc['params']:
                if p['model'] and p['expr'].endswith(('Bore','Window')):
                    p['expr'] += divisor
            for c in self.doc['components']:
                self.doc['features'].append(self.scale(c['id'], c['name']))

    def wheel(self):
        self.param('PitchDiameter', 'Module * Teeth')
        if self.helical:
            fs = self.doc['features']
            # Retain the native mirror for double helices. Perform the scale
            # after both rows, before the independent through bore.
            fs[-2:] = [self.scale(self.source_component, 'Wheel', 'FaceWidth / ' + self.dims['FaceWidth']),
                       dict(type='cylinder', id=self.uid(), component=self.source_component, name='Through bore',
                            participants=['Wheel'], axis=[0.,0.,1.], base=[0.,0.,-1.], height='FaceWidth + 2 mm',
                            radius='Bore / 2', operation='cut', suppressed=False,
                            param_names=[self.dimension(),self.dimension()])]
            self.doc['visibility']['hidden_sketches'] = [f['id'] for f in fs if f['type']=='sketch']

    def build(self):
        for name, expr in self.dims.items():
            self.param(name, expr, '' if name == self.selector else 'deg' if name == 'HelixAngle' else 'mm')
        self.doc['favorites'] = list(self.dims)
        available = sorted(self.profiles, key=float)
        self.params[self.selector]['comment'] = 'Choose ' + ', '.join(available) + ' or activate a configuration.'
        self.rules.append(dict(id='profiles', name='Available ' + self.selector, enabled=True, enforce_on_edit=True,
                           length_unit='mm', condition=dict(type='always'),
                           effect=dict(type='allow_parameter_values', parameter=self.selector, expressions=available)))
        self.add_profiles()
        if self.drive:
            self.pair()
        else:
            self.wheel()
        rows = []
        identities = {}
        for file, dims in self.rows:
            title = ' · '.join(k + ' ' + v for k,v in dims.items() if k in
                               ('Module','Teeth','Ratio','FaceWidth','Bore','HelixAngle'))
            if self.dims == dims:
                active = title
            idx = self.uid()
            rows.append(dict(id=idx, name=title, cells=list(dims.values())))
            identities[str(idx)] = int(sha256(file.name.encode()).hexdigest()[:16],16)
        self.doc['configs'] = dict(active=active, columns=[dict(param=name) for name in self.dims],
                                   rows=rows, rules=self.rules, row_identities=identities)
        return self.doc


def family(item):
    folder = ROOT / ('gear-drives' if item in DRIVES else 'gears') / item
    files = [folder/'model.sc', *sorted((folder/'variants').glob('*.sc'))]
    return {path:read(path) for path in files}


def verify(path, item):
    """Exercise the default, another tooth profile and another configuration."""
    doc = read(path)
    table = doc['configs']
    active = next(r for r in table['rows'] if r['name'] == table['active'])
    other = next(r for r in table['rows'] if r['cells'][0] != active['cells'][0]
                 and r['cells'][1] != active['cells'][1])
    p = Part()
    p.add('config.table')
    p.add('inspect.measure')
    p.add('parameters.change', name=table['columns'][1]['param'], expression=other['cells'][1])
    p.add('inspect.measure')
    p.add('config.activate', row=other['name'], refuse_failures=True)
    p.add('inspect.measure')
    if item in DRIVES:
        p.add('joint.drive', joint='Input pinion', value=90)
        p.add('joint.list')
        p.add('inspect.interference')
    body = 'Output wheel' if item in DRIVES else 'Pinion' if item == 'spur-gear' else 'Wheel'
    p.add('model.faces', body=body)
    result = run(p.steps, '--in', path)
    assert result[0]['matches'] and result[4]['matches'] and not result[2]['errors'], path
    dims = {column['param']:v for column,v in zip(table['columns'], other['cells'], strict=True)}
    for report in (result[1], result[3], result[5]):
        n = 4 if item == 'compound-gear-train' else 2 if item in DRIVES else 1
        assert len(report['bodies']) == n and all(b['closed'] and b['volume_mm3'] > 0 for b in report['bodies'])
    if item in DRIVES:
        turn = result[7]['joints'][-1]['values'][0]['value']
        sign = 1 if item == 'compound-gear-train' else -1
        assert abs(turn - sign * 90 / float(dims['Ratio'])) < .001, path
    bore = float(dims.get('Bore', dims.get('OutputBore')).split()[0])
    assert any(abs(2*f['cylinder']['radius'] - bore) < .001 for f in result[-1]['faces'] if 'cylinder' in f)


def generate(item):
    sources = family(item)
    if all('configs' in doc for doc in sources.values()):
        return
    if any('configs' in doc for doc in sources.values()):
        raise ValueError('Regenerate all raw gear variants in ' + item + ' before applying configurations.')
    with tempfile.TemporaryDirectory() as folder:
        for path in sources:
            setup = Configurator(item, sources, path)
            assert len(setup.profiles) == (2 if setup.helical else 3 if setup.drive else 4)
            output = Path(folder) / path.name
            write(output, setup.build())
            assert read(output)['configs']['rows']
        for path in sources:
            path.write_bytes((Path(folder) / path.name).read_bytes())
    print(f'Configured {item} ({len(sources)} files)', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=DRIVES + WHEELS)
    parser.add_argument('--check', action='store_true', help='Verify edits in each default document with SolidCraft.')
    args = parser.parse_args()
    families = [args.item] if args.item else DRIVES + WHEELS
    for item in families:
        generate(item)
    if args.check:
        for item in families:
            verify(next(iter(family(item))), item)
            print('Verified', item, flush=True)

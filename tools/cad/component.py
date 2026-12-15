"""Common export path for dimension-driven SolidCraft component families."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from motion import ROOT, Part, run


def _template(make, name, table, notes, units, path):
    first, initial = next(iter(table.items()))
    model = make(initial)
    keys = set()
    for step in model.steps:
        if step['command'] != 'parameters.add':
            continue
        p = step['params']
        key = p['name']
        keys.add(key)
        p['favorite'] = key in initial or key in notes
        if key in notes:
            p['comment'] = notes[key]
        if key in initial:
            p['expression'] = units(key, initial[key])
    assert keys.issuperset(initial), (name, set(initial) - keys)
    model.add('config.configure', params=list(initial))
    model.add('config.row', name='Default', rename=first)
    for code, dims in list(table.items())[1:]:
        model.add('config.row', name=code, values={k: units(k, v) for k, v in dims.items()})
    run(model.steps, '--save', path)
    doc = read(path)
    doc['configs']['row_identities'] = {
        str(row['id']): int.from_bytes(sha256(f"{name}/{row['name']}".encode()).digest()[:6], 'big')
        for row in doc['configs']['rows']}
    return doc


def _verify(path, code, table, bodies):
    check = Part()
    check.add('config.table')
    check.add('inspect.measure')
    if len(table) > 1 and code == next(iter(table)):
        check.add('config.activate', row=next(reversed(table)), refuse_failures=True)
        check.add('inspect.measure')
    active, *reports = run(check.steps, '--in', path)
    assert active['active'] == code and active['matches'] and len(active['rows']) == len(table), path
    for report in reports:
        if 'body_count' not in report:
            assert report['matches'], path
            continue
        assert report['body_count'] == bodies and not report.get('unmeasured_bodies'), (path, report['body_count'])
        assert all(b['closed'] and b['volume_mm3'] > 0 and b['material'] != 'Default'
                   for b in report['bodies']), path


def build(group, slug, name, make, rows, *, options, description, application, principle,
          keywords, specs=None, seat=None, standard='Metric', source='Purchased', family=None,
          bodies=1, notes=None, units=None, **extra):
    """Write each native file with its selected configuration already active.

    Map a visible field to a parameter name or a function returning display text.
    Only dimensions that can share the same feature tree belong in one table.
    """
    folder = ROOT.parent / group / slug
    data = dict(name=name, standard=standard, source=source, description=description,
                application=application, principle=principle, keywords=keywords, **extra)
    if family:
        data['family'] = family

    def value(key, number):
        return f"{number:g} {(units or {}).get(key, 'mm')}".rstrip()

    def fields(mapping, row):
        if callable(mapping):
            return mapping(row)
        return {label: (key(row) if callable(key) else value(key, row[key]) if key in row else key)
                for label, key in (mapping or {}).items()}

    table, variants = {}, []
    rows = list(rows)
    for d in rows:
        assert list(d) == list(rows[0]), slug
        choices = fields(options, d)
        code = ' × '.join(map(str, choices.values()))
        assert code not in table, (slug, code)
        table[code] = d
        ident = '-'.join(f'{v:g}' for v in d.values()).replace('.', 'p').replace('--', '-n')
        ident = 's' + re.sub(r'[^a-z0-9-]', '', ident)
        variant = dict(id=ident, options=choices, specs=fields(specs, d), seat=fields(seat, d))
        variants.append(variant)

    def dump(obj):
        return json.dumps(obj, ensure_ascii=False)

    assert variants and len({v['id'] for v in variants}) == len(rows), slug
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        doc = _template(make, name, table, notes or {}, value, work / 'template.sc')
        for i, (variant, (code, dims)) in enumerate(zip(variants, table.items())):
            params = [dict(p, expr=value(p['name'], dims[p['name']])) if p['name'] in dims else p
                      for p in doc['params']]
            path = work / ('variants/' + variant['id'] + '.sc' if i else 'model.sc')
            path.parent.mkdir(exist_ok=True)
            write(path, dict(doc, name=name + ' ' + code, params=params, configs=dict(doc['configs'], active=code)))
            _verify(path, code, table, bodies)
        (folder / 'variants').mkdir(parents=True, exist_ok=True)
        for pattern in ('model.sc', 'variants/*.sc'):
            for path in work.glob(pattern):
                (folder / path.relative_to(work)).write_bytes(path.read_bytes())
    header = ''.join(f'{key}: {dump(v)}\n' for key, v in data.items())
    (folder / 'item.yml').write_text(header + 'variants:\n' + ''.join(
        '  - ' + dump(v) + '\n' for v in variants))
    inputs = ', '.join(f'`{key}`' for key in rows[0])
    (folder / 'README.md').write_text(
        f'# {name}\n\n{description}\n\n{application}\n\n{principle}\n\n'
        f'## Edit in SolidCraft\n\nChoose a size in **Config Table** before editing {inputs} '
        'under **Parameters → Named**. Keep the displayed units. Changing rows resets those values.\n')
    print(f'{slug}: {len(variants)} models verified', flush=True)

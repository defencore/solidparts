"""Add native SolidCraft sizing tables to the screw models and kits.

Run after screws.py. The active row keeps each published size. The table
updates all dimensions together, including the hidden tool in a kit.
"""
import hashlib
import io
import json
import zipfile

from custom_screws import STANDARDS, dimensions
from thread_controls import install
from screws import (
    FLAT, LENGTHS, ROOT, configurations, model_path,
)


def choices(style, nominal, size, kit):
    # Keep the starting size first, followed by a fixed partial-thread example.
    # Other rows use the reference extent for each size and standard.
    standard = STANDARDS[style][0]
    yield f'{standard} M{nominal} × {size}', dimensions(style, nominal, size, 0, kit)
    partial = size // 2
    yield (f'Custom M{nominal} × {size} · {partial} mm thread',
           dimensions(style, nominal, size, 0, kit, partial))
    for code, standard in enumerate(STANDARDS[style]):
        for d, lengths in LENGTHS.items():
            for length in lengths:
                if code == 0 and (d, length) == (nominal, size):
                    continue
                if standard in ('ISO 4014', 'DIN 931') and length <= 2*d + 6:
                    continue
                yield f'{standard} M{d} × {length}', dimensions(style, d, length, code, kit)


def configure(doc, style, d, length, kit):
    assert doc['format'] == 'solidcraft/90'
    params = {p['name']: p for p in doc['params']}
    # Reuse the same row ids if run again on a configured document.
    if 'configs' in doc:
        assert 'ThreadLength' in params
        doc['next_id'] = min(row['id'] for row in doc['configs']['rows'])
    start = doc['next_id']
    sequence = list(choices(style, d, length, kit))
    active, defaults = sequence[0]
    name = f'{style}/{d}-{length}/{kit}'
    rows, identities = [], {}
    for index, (label, values) in enumerate(sequence, start=start):
        rows.append(dict(id=index, name=label, cells=[values[k] for k in defaults]))
        # Row identities are independent of row order, including across rebuilds.
        key = hashlib.sha256(f'{name}/{label}'.encode()).digest()[:6]
        identities[str(index)] = int.from_bytes(key, 'big')
    doc['configs'] = dict(active=active, columns=[{'param': k} for k in defaults],
                          rows=rows, row_identities=identities)
    doc['next_id'] = start + len(rows)
    doc['favorites'] = ['Length', 'ThreadLength']
    datum = 'top of the head' if style == FLAT else 'bearing face under the head'
    params['Length']['comment'] = f'Distance from the {datum} to the tip. Enter a length in mm.'
    params['Nominal']['comment'] = 'Use the configuration table to change diameter, head and mounting sizes together.'
    doc['params'] = list(params.values())
    thread, = [feature for feature in doc['features'] if feature['type'] == 'thread']
    install(doc, 'Length - HeadHeight' if style == FLAT else 'Length - Nominal * 0.04')
    if not thread.get('param_names'):
        # A full-length thread in the original ISO 4017 has no extent parameter.
        # Allocate after the hidden cutter's parameters so its references survive.
        occupied = {key for f in doc['features'] for key in f.get('param_names', [])}
        thread['param_names'] = [f'd{1 + max(int(key[1:]) for key in occupied)}']


def configured(path, style, d, length, kit):
    with zipfile.ZipFile(path) as source:
        doc = json.loads(source.read('document.json'))
        configure(doc, style, d, length, kit)
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as target:
            for entry in source.infolist():
                data = source.read(entry)
                if entry.filename == 'document.json':
                    data = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
                target.writestr(zipfile.ZipInfo(entry.filename), data, compress_type=zipfile.ZIP_DEFLATED)
        return output.getvalue()


def files():
    for style in STANDARDS:
        for d, length in configurations():
            yield model_path(style, d, length), style, d, length, False
            yield ROOT / style / 'kits' / f'm{d}-{length}.sc', style, d, length, True


if __name__ == '__main__':
    models = {path: configured(path, *args) for path, *args in files()}
    for path, data in models.items():
        if path.read_bytes() != data:
            path.write_bytes(data)
    print(f'Configured {len(models)} native files.')

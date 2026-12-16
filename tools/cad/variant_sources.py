"""Lossless source storage for families of SolidCraft sizes.

The catalog and the plugin's sparse checkout both use this module. Keep it
stdlib-only. A family keeps its default design and any other required masters.
Each generated file selects a row on a master or supplies a complete document
when its feature history is different. The latter share one XZ dictionary.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import lzma
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import zlib
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED


SCHEMA = 'solidparts/variants-1'
DEFAULT = 'model.sc'
SUBDIRS = ('variants', 'kits', 'seats', 'pilots')
CONTAINER = b'{"format":"solidcraft-container/1"}'
MIB = 1024 * 1024
MAX_PACKED = 8 * MIB
MAX_FAMILY = 32 * MIB
MAX_DOCUMENT = 4 * MIB
MAX_FILES = 512


def _check(ok, message):
    if not ok:
        raise ValueError(message)


def _json(value, ascii_only=False):
    return json.dumps(value, separators=(',', ':'), ensure_ascii=ascii_only, allow_nan=False).encode()


def _unique(pairs):
    obj = dict(pairs)
    _check(len(obj) == len(pairs), 'Duplicate key in variant links')
    return obj


def _path(folder, name):
    _check(isinstance(name, str) and (name == DEFAULT or
           re.fullmatch(r'(variants|kits|seats|pilots)/[a-z0-9][a-z0-9._-]{0,155}\.sc', name)),
           f'Unsafe variant path: {name!r}')
    path = folder / name
    _check(not any(p.is_symlink() for p in (folder, path.parent, path)),
           f'Unexpected symlink in variant path: {path}')
    return path


def _read(path):
    _check(path.is_file() and 0 < path.stat().st_size <= MAX_DOCUMENT, f'Missing or oversized variant: {path}')
    with path.open('rb') as f:
        data = f.read(MAX_DOCUMENT + 1)
    _check(0 < len(data) <= MAX_DOCUMENT, f'Unexpected variant size: {path}')
    return data


def _document(data):
    with ZipFile(BytesIO(data)) as z:
        _check(sorted(z.namelist()) == ['container.json', 'document.json'], 'Expected a standalone design')
        container = z.getinfo('container.json')
        doc = z.getinfo('document.json')
        _check(container.file_size <= 65536 and doc.file_size <= MAX_DOCUMENT and
               all(i.compress_type in (ZIP_DEFLATED, ZIP_STORED) and not i.flag_bits & 1
                   for i in (container, doc)),
               'Oversized or unsupported design archive')
        _check(json.loads(z.read(container))['format'] == 'solidcraft-container/1', 'Unsupported container')
        # Three ZIP layouts from the native CLI and the original Python exporters.
        profile = 0 if doc.external_attr == 0o600 << 16 else (1 if container.compress_type else 2)
        return z.read(doc), profile


def _archive(raw, profile, level):
    out = BytesIO()
    with ZipFile(out, 'w') as z:
        for filename, data in [('document.json', raw), ('container.json', CONTAINER)]:
            info = ZipInfo(filename)
            info.create_system = 3
            info.external_attr = (0o100644 if profile else 0o600) << 16
            if profile and filename == 'container.json':
                info.extract_version = info.create_version = 10
            stored = profile == 2 and filename == 'container.json'
            z.writestr(info, data, compress_type=ZIP_STORED if stored else ZIP_DEFLATED, compresslevel=level)
    return out.getvalue()


def _shape(doc):
    """Group only identical feature histories, rows, appearances and assemblies."""
    base = dict(doc, name='', params=[dict(p, expr='') for p in doc['params']])
    if 'configs' in doc:
        base['configs'] = dict(doc['configs'], active='')
    return sha256(_json(base)).digest()


def _select(source, name, row, overrides):
    doc = dict(source, name=name)
    # A single override must never expand into a list of repeated expressions.
    parameters = {p['name'] for p in source['params']}
    _check(len(parameters) == len(source['params']), 'Duplicate template parameters')
    values = {}
    if row is not None:
        config = doc['configs'] = dict(source['configs'], active=row)
        selected = [entry for entry in config['rows'] if entry['name'] == row]
        _check(len(selected) == 1, f'Missing or duplicate configuration row: {row}')
        values = {col['param']: cell for col, cell in zip(config['columns'], selected[0]['cells'], strict=True)}
    _check(overrides.keys() <= parameters, 'Unknown variant parameter')
    values.update(overrides)
    doc['params'] = [dict(p, expr=values.get(p['name'], p['expr'])) for p in source['params']]
    return doc


def _reference(master, base, doc, raw):
    row = doc.get('configs', {}).get('active')
    name = doc['name']
    selected = _select(base, name, row, {})
    overrides = {p['name']: p['expr'] for p, q in zip(doc['params'], selected['params'], strict=True)
                 if p['expr'] != q['expr']}
    result = _select(base, name, row, overrides)
    for ascii_only in (False, True):
        if _json(result, ascii_only) == raw:
            return dict(source=master, name=name, row=row, params=overrides, ascii=ascii_only)


def pack_family(folder):
    """Return a variants.links payload, or None when keeping the files is smaller."""
    folder = Path(folder)
    paths = [DEFAULT]
    for sub in SUBDIRS:
        _check(not (folder / sub).is_symlink(), f'Unexpected variant symlink: {sub}')
        paths.extend(sub + '/' + p.name for p in sorted((folder / sub).glob('*.sc')))
    if len(paths) == 1:
        return None
    _check(len(paths) <= MAX_FILES, 'Too many variant files')
    groups, inputs = {}, {}
    total = 0
    for name in paths:
        data = _read(_path(folder, name))
        raw, profile = _document(data)
        total += len(raw)
        _check(total <= MAX_FAMILY, 'Oversized variant family')
        doc = json.loads(raw)
        groups.setdefault(_shape(doc), []).append(name)
        inputs[name] = (data, raw, profile, doc)

    sources = {DEFAULT: sha256(inputs[DEFAULT][0]).hexdigest()}
    files = {}
    for names in groups.values():
        master = names[0]
        for name in names:
            if name == DEFAULT or (name == master and len(names) > 1):
                continue
            data, raw, profile, doc = inputs[name]
            level = next((n for n in (9, 6) if _archive(raw, profile, n) == data), None)
            if level is None:
                continue  # Keep any non-reproducible archive in the checkout.
            recipe = None
            if name != master:
                recipe = _reference(master, inputs[master][3], doc, raw)
            if recipe is not None:
                sources[master] = sha256(inputs[master][0]).hexdigest()
            else:
                recipe = dict(document=raw.decode('utf-8'))
            # Deflate implementations can differ between build hosts. Authenticate the
            # exact native payload here. The plugin also checks the site's archive hash.
            files[name] = dict(sha256=sha256(raw).hexdigest(), profile=profile, level=level, **recipe)

    if not files:
        return None
    manifest = _json(dict(schema=SCHEMA, sources=sources, files=files))
    _check(len(manifest) <= MAX_FAMILY, 'Oversized variant manifest')
    packed = lzma.compress(manifest, preset=2)
    if len(packed) >= sum(len(inputs[name][0]) for name in files):
        return None
    _check(len(packed) <= MAX_PACKED, 'Oversized variant links')
    return packed


def _manifest(packed):
    _check(isinstance(packed, bytes) and 0 < len(packed) <= MAX_PACKED, 'Invalid variant links size')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=16 * MIB)
    data = decoder.decompress(packed, max_length=MAX_FAMILY + 1)
    _check(decoder.eof and not decoder.unused_data and len(data) <= MAX_FAMILY,
           'Truncated, oversized or trailing data in variant links')
    links = json.loads(data, object_pairs_hook=_unique)
    _check(isinstance(links, dict) and set(links) == {'schema', 'sources', 'files'} and
           links['schema'] == SCHEMA, 'Unknown variant links schema')
    sources, files = links['sources'], links['files']
    _check(isinstance(sources, dict) and DEFAULT in sources and isinstance(files, dict) and files and
           not sources.keys() & files.keys() and len(sources) + len(files) <= MAX_FILES,
           'Invalid variant file list')
    return sources, files


def _restore(entry, sources):
    common = {'sha256', 'profile', 'level'}
    _check(isinstance(entry, dict) and common <= entry.keys() and
           type(entry['profile']) is int and entry['profile'] in (0, 1, 2) and
           type(entry['level']) is int and entry['level'] in (6, 9), 'Invalid variant ZIP profile')
    if 'document' in entry:
        _check(set(entry) == common | {'document'} and isinstance(entry['document'], str),
               'Invalid variant document')
        raw = entry['document'].encode()
        _check(0 < len(raw) <= MAX_DOCUMENT and isinstance(json.loads(raw), dict), 'Invalid native document')
        return raw
    _check(set(entry) == common | {'source', 'name', 'row', 'params', 'ascii'} and
           isinstance(entry['source'], str) and entry['source'] in sources and
           isinstance(entry['name'], str) and isinstance(entry['row'], (str, type(None))) and
           isinstance(entry['ascii'], bool) and isinstance(entry['params'], dict) and
           all(isinstance(v, str) for v in entry['params'].values()), 'Invalid variant reference')
    doc = _select(sources[entry['source']], entry['name'], entry['row'], entry['params'])
    return _json(doc, entry['ascii'])


def unpack_family(folder, packed):
    """Return only the generated relative paths and bytes. Never modify the filesystem."""
    folder = Path(folder)
    try:
        required, entries = _manifest(packed)
        total = 0
        sources, result = {}, {}
        for name, digest in required.items():
            data = _read(_path(folder, name))
            _check(sha256(data).hexdigest() == digest, f'Stale variant template: {folder / name}')
            raw, _ = _document(data)
            total += len(raw)
            _check(total <= MAX_FAMILY, 'Oversized variant sources')
            sources[name] = json.loads(raw)
        for name, entry in entries.items():
            _path(folder, name)
            raw = _restore(entry, sources)
            total += len(raw)
            _check(len(raw) <= MAX_DOCUMENT and total <= MAX_FAMILY, 'Oversized variant family')
            _check(sha256(raw).hexdigest() == entry['sha256'], f'Variant hash mismatch: {folder / name}')
            result[name] = _archive(raw, entry['profile'], entry['level'])
        return result
    except (BadZipFile, zlib.error, lzma.LZMAError, KeyError, TypeError, RecursionError) as exc:
        raise ValueError(f'Invalid variant links in {folder}: {exc}') from exc


def read_links(path):
    _check(not path.is_symlink() and path.is_file() and path.stat().st_size <= MAX_PACKED,
           f'Invalid variant source: {path}')
    return path.read_bytes()


def variants(catalog):
    """Validate each family before exposing its generated files to either builder."""
    _check(catalog.is_dir() and not catalog.is_symlink(), f'Invalid catalog: {catalog}')
    for source in sorted(catalog.rglob('variants.links')):
        _check(source.resolve() == source.absolute(), f'Unexpected link: {source}')
        for name, data in unpack_family(source.parent, read_links(source)).items():
            yield source.parent / name, data


def repack(folder):
    source = folder / 'variants.links'
    if source.exists():
        masters, outputs = _manifest(read_links(source))
        for name in masters.keys() | outputs.keys():
            _check(_path(folder, name).is_file(), f'Missing {name}. Run npm run models before editing.')
    packed = pack_family(folder)
    _check(packed, f'No reproducible size savings in {folder}')
    outputs = unpack_family(folder, packed)
    for name, data in outputs.items():
        _check(_read(folder / name) == data, f'Cannot reproduce {folder / name}')
    with TemporaryDirectory(dir=folder) as tmp:
        staged = Path(tmp) / source.name
        staged.write_bytes(packed)
        staged.replace(source)
    return len(outputs)


def restore(catalog):
    """Populate a sparse plugin checkout. Never replace existing files."""
    count = 0
    for target, data in variants(catalog):
        if target.exists():
            _check(_read(target) == data, f'Conflicting local file: {target}')
            continue
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as output:
            output.write(data)
        count += 1
    return count


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--pack', type=Path, metavar='FAMILY', help='Rebuild links from a complete model family')
    action.add_argument('--restore', type=Path, metavar='CATALOG', help='Expand sizes in a clean plugin checkout')
    args = parser.parse_args()
    if args.pack:
        print('Packed', repack(args.pack), 'native sizes. Run npm run models -- --update-ignore.')
    else:
        print('Restored', restore(args.restore), 'native sizes')

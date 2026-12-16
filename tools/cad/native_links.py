"""Build portable SolidCraft downloads from lightweight linked.sc assemblies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from zipfile import ZipFile

from motion import CLI, cli_env


def _document(path):
    with ZipFile(path) as archive:
        if archive.namelist().count('document.json') != 1:
            raise ValueError(f'{path}: expected one SolidCraft document')
        return json.loads(archive.read('document.json'))


def _run(source, commands):
    args = [CLI, 'run', '-', '--param-check', 'strict', '--results']
    if source:
        args.extend(['--in', str(source)])
    result = subprocess.run(args, input=json.dumps(commands), capture_output=True,
                            text=True, env=cli_env(), timeout=300)
    if result.returncode:
        raise ValueError(f'{source}: {result.stderr.strip()}')
    return json.loads(result.stdout)


def _build(source, output):
    links, report, saved = _run(source, [
        {'command': 'component.links'},
        {'command': 'inspect.measure'},
        {'command': 'file.save', 'params': dict(path=str(output), cache=False,
            preview=False, linked_bodies=True, compression='compact')},
    ])
    original = _document(source)['links']
    if (len(links['links']) != len(original) or saved.get('warnings') or
            any(not link['found'] or link.get('changed') is not False for link in links['links'])):
        raise ValueError(f'{source}: missing or stale references, update links and save again')
    if not report['body_count'] or any(not b['closed'] or b['volume_mm3'] <= 0 for b in report['bodies']):
        raise ValueError(f'{source}: expected a nonempty solid assembly')

    # file.save rebases paths against the temporary directory. The final
    # model.sc sits next to linked.sc, so restore its original relative paths.
    doc = _document(output)
    if doc.get('linked_bodies_left_out') or doc.get('links', {}).keys() != original.keys():
        raise ValueError(f'{source}: incomplete embedded design')
    features = {f['id']: f for f in doc['features']}
    staged = output.with_suffix('.rebased')
    with ZipFile(output) as archive, ZipFile(staged, 'w') as portable:
        for key, link in doc['links'].items():
            link['path'] = original[key]['path']
            records = features[link['feature']].get('records_blob')
            if not records or not archive.getinfo(records).file_size:
                raise ValueError(f'{source}: missing embedded geometry for {link["path"]}')
        for entry in archive.infolist():
            data = (json.dumps(doc, separators=(',', ':')).encode()
                    if entry.filename == 'document.json' else archive.read(entry))
            portable.writestr(entry, data)
    staged.replace(output)


def prepare_native(root, materialize):
    """Check every path before invoking SolidCraft, then build children first."""
    root = root.resolve()
    fingerprints = {}
    active = set()
    sources = set(root.rglob('linked.sc'))

    def visit(path):
        if not path.is_relative_to(root) or path.suffix != '.sc' or path.resolve() != path:
            raise ValueError(f'Unsafe catalog reference: {path}')
        if not path.is_file():
            raise ValueError(f'Missing catalog reference: {path}')
        if path in active:
            raise ValueError(f'Cyclic design link: {path}')
        if path in fingerprints:
            return fingerprints[path]
        if path.name == 'model.sc' and path.with_name('linked.sc') in sources:
            raise ValueError(f'{path}: reference linked.sc directly')
        active.add(path)
        doc = _document(path)
        links = doc.get('links', {})
        if path in sources:
            if path.with_name('module.links').exists() or path.with_name('variants.links').exists():
                raise ValueError(f'{path}: conflicting assembly or size sources')
            if not links or doc.get('linked_bodies_left_out') is not True:
                raise ValueError(f'{path}: save linked.sc with linked_bodies=false and at least one link')
        elif links or doc.get('linked_bodies_left_out'):
            raise ValueError(f'{path}: nested assemblies must reference a catalog linked.sc')
        digest = sha256(path.relative_to(root).as_posix().encode() + b'\0')
        digest.update(sha256(path.read_bytes()).digest())
        for link in links.values():
            name = link['path']
            if not name or Path(name).is_absolute() or ':' in name or '\\' in name:
                raise ValueError(f'{path}: expected a relative catalog reference: {name}')
            child = (path.parent / name).resolve()
            if child != Path(os.path.abspath(path.parent / name)):
                raise ValueError(f'{path}: unsafe symlink in {name}')
            digest.update(visit(child).encode())
        active.remove(path)
        fingerprints[path] = digest.hexdigest()
        return fingerprints[path]

    if not sources:
        return
    for source in sorted(sources):
        visit(source)
    version = subprocess.check_output([CLI, '--version'], env=cli_env(), timeout=30)
    for path, fingerprint in fingerprints.items():
        if path in sources:
            key = sha256(version + fingerprint.encode()).hexdigest()
            materialize(path.with_name('model.sc'), key, lambda out, src=path: _build(src, out))

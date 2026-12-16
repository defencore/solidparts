"""Run with python3 tools/cad/test_native_links.py and the SolidCraft CLI."""
import json
import lzma
from pathlib import Path
from shutil import copyfile, copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import cell
import linked_models
from configure_pairs import read, write
from module_links import prepare_modules
from native_links import _document, _run, prepare_native
from native_format import original_format
from variant_sources import pack_family, repack, restore, unpack_family


class VariantLinks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        family = self.root / 'original'
        self.checkout = self.root / 'checkout'

        def make(path, size, kind='part', width='4 mm'):
            target = family / path
            target.parent.mkdir(parents=True, exist_ok=True)
            write(target, dict(
                format='solidcraft/92', units='mm', name=f'{kind} Ø{size}',
                params=[dict(name='Diameter', expr=f'{size} mm'), dict(name='Width', expr=width)],
                configs=dict(active=str(size), columns=[dict(param='Diameter')],
                             rows=[dict(name=str(i), cells=[f'{i} mm'], id=2**63+i) for i in (6, 8)]),
                features=[dict(type='cylinder', name=kind, height='Width', radius='Diameter/2',
                               base=[-0.0, 0, 0], operation='new_body', body_names=[kind])]))
            return target.read_bytes()

        make('model.sc', 6)
        make('seats/6.sc', 6, 'seat')
        self.expected = {
            'variants/8.sc': make('variants/8.sc', 8),
            'variants/8wide.sc': make('variants/8wide.sc', 8, width='5 mm'),
            'seats/8.sc': make('seats/8.sc', 8, 'seat'),
            'kits/8.sc': make('kits/8.sc', 8, 'different history'),
        }
        self.packed = pack_family(family)
        self.links = json.loads(lzma.decompress(self.packed))
        for source in ('model.sc', 'seats/6.sc'):
            target = self.checkout / source
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(family / source, target)

    def test_rows_overrides_and_different_histories_restore_exactly(self):
        files = self.links['files']
        self.assertEqual(files['variants/8.sc']['source'], 'model.sc')
        self.assertEqual(files['variants/8.sc']['row'], '8')
        self.assertEqual(files['variants/8.sc']['params'], {})
        self.assertEqual(files['variants/8wide.sc']['params'], {'Width': '5 mm'})
        self.assertEqual(files['seats/8.sc']['source'], 'seats/6.sc')
        self.assertIn('document', files['kits/8.sc'])
        self.assertLess(len(self.packed), sum(map(len, self.expected.values())))
        self.assertEqual(unpack_family(self.checkout, self.packed), self.expected)
        self.assertFalse((self.checkout / 'variants').exists())

    def test_missing_and_changed_masters(self):
        seat = self.checkout / 'seats/6.sc'
        doc = read(seat)
        seat.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            unpack_family(self.checkout, self.packed)
        doc['features'][0]['height'] = '9 mm'
        write(seat, doc)
        with self.assertRaisesRegex(ValueError, 'Stale'):
            unpack_family(self.checkout, self.packed)

    def test_sparse_checkout_repack_and_local_edits(self):
        links = self.checkout / 'variants.links'
        links.write_bytes(self.packed)
        with self.assertRaisesRegex(ValueError, 'Missing'):
            repack(self.checkout)
        self.assertEqual(restore(self.checkout), len(self.expected))
        self.assertEqual(restore(self.checkout), 0)
        self.assertEqual(repack(self.checkout), len(self.expected))
        self.assertEqual(unpack_family(self.checkout, links.read_bytes()), self.expected)
        size = self.checkout / 'variants/8.sc'
        size.write_bytes(b'edited locally')
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            restore(self.checkout)
        self.assertEqual(size.read_bytes(), b'edited locally')

    def test_invalid_references_and_damaged_payloads(self):
        for payload in (self.packed[:-1], self.packed + self.packed):
            with self.assertRaises(ValueError):
                unpack_family(self.checkout, payload)
        for change in (dict(row='missing'), dict(source='../other.sc'), dict(params={'Unknown': '0'}),
                       dict(params={'Width': '6 mm'}), dict(profile=False)):
            links = json.loads(lzma.decompress(self.packed))
            links['files']['variants/8.sc'].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                unpack_family(self.checkout, lzma.compress(json.dumps(links).encode(), preset=1))

    def test_output_paths_cannot_escape_or_replace_a_master(self):
        for path in ('../outside.sc', str(self.root / 'absolute.sc'), 'variants/../outside.sc',
                     'variants/subfolder/size.sc', 'model.sc', 'seats/6.sc'):
            links = json.loads(lzma.decompress(self.packed))
            files = links['files']
            files[path] = files.pop('variants/8.sc')
            with self.subTest(path=path), self.assertRaises(ValueError):
                unpack_family(self.checkout, lzma.compress(json.dumps(links).encode(), preset=1))
        (self.checkout / 'variants').symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            unpack_family(self.checkout, self.packed)


class NativeLinks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / 'catalog'
        self.enterContext(patch.multiple(linked_models, CATALOG=self.root, CACHE=self.root.parent / 'cache'))
        self.bearing = self.root / 'parts/bearing/model.sc'
        self.stage = self.root / 'robotics/stage/linked.sc'
        self.machine = self.root / 'cnc/machines/example/mill/linked.sc'
        for path in (self.bearing, self.stage, self.machine):
            path.parent.mkdir(parents=True)
        self.catalog = Path(__file__).resolve().parents[2] / 'catalog'
        copyfile(self.catalog / 'motion/bearings/shielded-ball-bearing/model.sc', self.bearing)

    def test_direct_cell_build_checks_cached_models_and_preserves_edits(self):
        stock = cell.Cell('plate', 'Plate', '', '', '')
        stock.box('Plate', [0, 0, 0], [30, 20, 4], '#aaaaaa')
        target = self.root / 'robotics/parts/plate/model.sc'
        cell.build(stock, target, stock.name)
        original = target.read_bytes()
        key = linked_models.cell_fingerprint(stock.name, cell.components(stock, []).steps)
        linked_models.materialize(target, key, lambda _: self.fail('unexpected catalog rebuild'))

        # An explicit run must still verify a cached model, and never publish failed checks.
        with patch.object(cell, 'verify', side_effect=ValueError('failed verification')):
            with self.assertRaisesRegex(ValueError, 'failed verification'):
                cell.build(stock, target, stock.name)
        self.assertEqual(target.read_bytes(), original)

        cell.build(stock, target, 'Updated plate')
        self.assertEqual(read(target)['name'], 'Updated plate')
        with ZipFile(target, 'a') as archive:
            archive.comment = b'local edit'
        edited = target.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Local changes'):
            cell.build(stock, target, 'Updated plate')
        self.assertEqual(target.read_bytes(), edited)

    def test_selected_gripper_uses_the_same_shared_stock_as_a_full_build(self):
        # The blank belongs to bearing-chuck even when only cable-chuck is requested.
        stock = Path('robotics/parts/grippers-stock/chuck-step-shoe')
        folder = self.root / stock
        folder.mkdir(parents=True)
        for name in ('item.yml', 'README.md'):
            copyfile(self.catalog / stock / name, folder / name)
        with patch.object(cell, 'BASE', self.root / 'robotics'):
            cell.generate('grippers', ['cable-chuck'])
        for name in ('item.yml', 'README.md', 'model.sc'):
            self.assertEqual((folder / name).read_bytes(), (self.catalog / stock / name).read_bytes(), name)

    def test_stock_updates_propagate_but_manual_edits_are_preserved(self):
        parts = Path('robotics/parts/module-parts')
        arm = Path('robotics/modules/pan-tilt-head')
        copytree(self.catalog / parts, self.root / parts)
        (self.root / arm).mkdir(parents=True)
        copyfile(self.catalog / arm / 'module.links', self.root / arm / 'module.links')
        model = self.root / arm / 'model.sc'
        prepare_modules(self.root, linked_models.materialize)
        self.assertEqual(model.read_bytes(), (self.catalog / arm / 'model.sc').read_bytes())
        motor = self.root / parts / 't8-rotary-module/model.sc'
        doc = read(motor)
        next(p for p in doc['params'] if p['name'] == 'Passage')['expr'] = '14'
        write(motor, doc)
        prepare_modules(self.root, linked_models.materialize)
        self.assertEqual(next(p['expr'] for p in read(model)['params'] if p['name'] == 'Passage'), '14')
        with ZipFile(model, 'a') as archive:
            archive.comment = b'manual edit'
        edited = model.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Local changes'):
            prepare_modules(self.root, linked_models.materialize)
        self.assertEqual(model.read_bytes(), edited)

    def test_nested(self):
        # A new assembly in any branch can reuse another branch's subassembly.
        self.machine = self.root / 'mechanisms/levers/example/linked.sc'
        self.machine.parent.mkdir(parents=True)
        for source, part, name, count in [(self.stage, self.bearing, 'Bearing', 10),
                                          (self.machine, self.stage, 'Stage', 2)]:
            cmds = [{'command': 'component.insert_design', 'params': dict(
                path=str(part), name=name, reuse=True, structure=part == self.stage,
                translate=[30*i, 0, 0] if count == 10 else [0, 30*i, 0])} for i in range(count)]
            cmds.append({'command': 'file.save', 'params': dict(
                path=str(source), linked_bodies=False, cache=False, compression='compact')})
            _run(None, cmds)
            self.assertEqual(len(_document(source)['links']), 1)
        self.assertEqual(len(_document(self.stage)['occurrences']), 10)
        prepare_native(self.root, linked_models.materialize)
        for source, count in [(self.stage, 140), (self.machine, 280)]:
            model = source.with_name('model.sc')
            self.assertLess(source.stat().st_size, model.stat().st_size)
            self.assertEqual(_document(source)['links']['1']['path'], _document(model)['links']['1']['path'])
            detached = self.root.parent / source.parent.name / 'model.sc'
            detached.parent.mkdir()
            copyfile(model, detached)
            links, report = _run(detached, [{'command': 'component.links'}, {'command': 'inspect.measure'}])
            self.assertFalse(links['links'][0]['found'])
            self.assertEqual(report['body_count'], count)
            self.assertTrue(all(body['closed'] for body in report['bodies']))

        def hashes():
            seen = {}
            prepare_native(self.root, lambda target, digest, build: seen.update({target: digest}))
            return seen

        before = hashes()
        copyfile(self.bearing, self.root.parent / 'backup.sc')
        with ZipFile(self.bearing, 'a') as archive:
            archive.comment = b'changed leaf'
        after = hashes()
        self.assertEqual(len(before), 2)
        self.assertTrue(all(after[key] != digest for key, digest in before.items()))
        copyfile(self.root.parent / 'backup.sc', self.bearing)
        _run(self.bearing, [{'command': 'parameters.change', 'params': dict(name='Width', expression='8 mm')},
                            {'command': 'file.save', 'params': dict(path=str(self.bearing), cache=False)}])
        with self.assertRaisesRegex(ValueError, 'stale'):
            prepare_native(self.root, linked_models.materialize)

    def test_original_format_is_only_used_for_exact_payloads(self):
        doc = read(self.catalog / 'fastening/self-tapping/pilot-test-strip/model.sc')
        current = dict(doc, format='solidcraft/92')
        self.assertEqual(original_format(current), doc)
        changed = dict(current, name='Independently edited strip')
        self.assertEqual(original_format(changed), changed)

    def test_invalid_references_never_reach_the_cli(self):
        def stub(path, link, slim=True):
            doc = dict(links={'1': dict(path=link)}, linked_bodies_left_out=slim)
            with ZipFile(path, 'w') as archive:
                archive.writestr('document.json', json.dumps(doc))

        stub(self.machine, '../../../../robotics/stage/linked.sc')
        (self.stage.parent / 'alias.sc').symlink_to(self.bearing)
        for link, message in [('missing.sc', 'Missing'), ('../../../outside.sc', 'Unsafe'),
                              (str(self.bearing), 'relative'), ('alias.sc', 'symlink'),
                              ('../../cnc/machines/example/mill/linked.sc', 'Cyclic')]:
            with self.subTest(link=link), self.assertRaisesRegex(ValueError, message):
                stub(self.stage, link)
                prepare_native(self.root, lambda *args: self.fail('attempted materialization'))
        stub(self.stage, '../../parts/bearing/model.sc', slim=False)
        with self.assertRaisesRegex(ValueError, 'linked_bodies=false'):
            prepare_native(self.root, linked_models.materialize)


if __name__ == '__main__':
    unittest.main()

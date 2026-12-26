"""Draft v2 factorial generator: phase width, PNG dedupe, bounded re-seed."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from PIL import Image, ImageChops, features


def load(name):
    path = Path(__file__).resolve().parents[1] / 'scripts' / name
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GEN = load('prepare_stage_a_factorial_heldout_v2.py')
V1 = GEN.V1
V1_RECORDS = GEN.load_v1_records()
V1_HASHES = {record[side] for record in V1_RECORDS for side in ('early', 'late')}


def snapped_background(name, ox, oy):
    """The v1 defect: any checker offset collapses to a 17-value phase."""
    if name == 'checker':
        return V1.paint_background(name, (ox + oy) % 17)
    return GEN._background(name, ox, oy).copy()


def distinct(images):
    return len({image.tobytes() for image in images})


def kinds(violations):
    return {item['kind'] for item in violations}


def named(violations, kind):
    return sorted(item['cases'] for item in violations if item['kind'] == kind)


def pick(cell, background, stratum=False):
    return [params for params in GEN.RENDER.build_plan(GEN.MASTER_SEED)
            if params['cell'] == cell and params['stratum'] is stratum
            and params['early_background'] == background]


class HeldoutFactorialV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The whole flow once, from the plan to the re-read files, off T7.
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.stage = Path(cls.tmp.name) / 'draft'
        cls.summary = GEN.generate(cls.stage)
        cells = {params['internal_id']: params['cell']
                 for params in GEN.RENDER.build_plan(GEN.MASTER_SEED)}
        permutation = GEN.json.loads(
            (cls.stage / 'private/permutation.json').read_bytes())
        cls.assignment = permutation['opaque_to_internal']
        cls.records = GEN.disk_records(
            cls.stage / 'blind-snapshot', cls.assignment, cells)

    def test_v1_checker_has_two_patterns_and_v2_has_the_full_period(self):
        self.assertEqual(
            distinct(V1.paint_background('checker', phase) for phase in range(17)), 2)
        width, height = GEN.PERIODS['checker']
        self.assertEqual((width, height), (60, 60))
        offsets = [(x, y) for x in range(width) for y in range(height)]
        # A (30, 30) shift maps the parity pattern onto itself: 3600 / 2.
        self.assertEqual(
            distinct(GEN.draw_background('checker', x, y) for x, y in offsets), 1800)
        self.assertEqual(
            distinct(snapped_background('checker', x, y) for x, y in offsets[:60]), 2)
        origin = GEN.draw_background('checker', 0, 0).tobytes()
        self.assertEqual(GEN.draw_background('checker', 60, 0).tobytes(), origin)
        self.assertEqual(GEN.draw_background('checker', 0, 60).tobytes(), origin)
        self.assertNotEqual(GEN.draw_background('checker', 30, 0).tobytes(), origin)

    def test_every_background_is_v1_art_with_every_offset_distinct(self):
        for name, (width, height) in GEN.PERIODS.items():
            with self.subTest(name):
                self.assertEqual(GEN.draw_background(name, 0, 0).tobytes(),
                                 V1.paint_background(name, 0).tobytes())
                if name not in ('checker', 'kiln'):
                    self.assertEqual(distinct(
                        GEN.draw_background(name, x, y)
                        for x in range(width) for y in range(height)), width * height)

    def test_dedupe_rejects_the_frozen_v1_set(self):
        violations = GEN.dedupe_violations(V1_RECORDS)
        self.assertEqual(kinds(violations), {'duplicate_pair', 'shared_png'})
        self.assertEqual(named(violations, 'duplicate_pair'), [['c17', 'c29']])
        self.assertEqual(named(violations, 'shared_png'), [
            ['c01', 'c02', 'c06', 'c22'], ['c14', 'c20'],
            ['c17', 'c29'], ['c18', 'c40'],
        ])

    def test_full_v2_set_is_clean_on_disk(self):
        plan = GEN.json.loads((self.stage / 'private/plan.json').read_bytes())
        self.assertEqual(plan[0]['expected_truth']['policy']['replaced_fraction'],
                         GEN.REPLACED_FRACTION_DEFINITION)
        self.assertNotEqual(V1.MAPPING.REPLACED_FRACTION_DEFINITION,
                            GEN.REPLACED_FRACTION_DEFINITION)
        self.assertEqual(len(self.records), 40)
        self.assertEqual(GEN.dedupe_violations(self.records, V1_HASHES), [])
        hashes = {record[side] for record in self.records for side in ('early', 'late')}
        self.assertEqual(len(hashes), 70)
        self.assertEqual(len({(r['early'], r['late']) for r in self.records}), 40)
        self.assertFalse(hashes & V1_HASHES)
        self.assertEqual(self.summary['verified_cases'], 40)
        self.assertEqual(self.summary['max_displacement_error_px'], 0)
        self.assertLessEqual(self.summary['max_replaced_fraction_error'], 0.02)
        for cell in V1.CELLS:
            self.assertEqual(self.summary['counts'][cell], {'main': 8, 'stratum_s': 2})
        self.assertEqual(V1.CHECK.snapshot_violations(self.stage / 'blind-snapshot'), [])
        with self.assertRaises(FileExistsError):
            GEN.generate(self.stage)

    def test_second_render_gives_the_same_hashes(self):
        GEN._background.cache_clear()
        V1._background.cache_clear()
        cases = GEN.json.loads(
            (self.stage / 'private/verification.json').read_bytes())['cases']
        by_id = {params['internal_id']: params
                 for params in GEN.RENDER.build_plan(GEN.MASTER_SEED)}
        for case in cases:
            images = GEN.render_case({**by_id[case['internal_id']], 'seed': case['seed']})
            self.assertEqual(
                [GEN.pixel_hash(image) for image in images],
                [case['early_sha256'], case['late_sha256']], case['internal_id'])

    def test_duplicated_case_is_caught_and_bound_fails_closed(self):
        first, second = pick('F0B0', 'checker')
        copied = {**second, 'seed': first['seed'], 'late_offset_px': first['late_offset_px']}
        with self.assertRaises(GEN.DedupeError) as caught:
            GEN.produce([first, copied], V1_HASHES, max_reseeds=0)
        reasons = caught.exception.reseed_log[-1]['reasons']
        self.assertEqual(kinds(reasons), {'duplicate_pair', 'shared_png'})
        self.assertEqual(named(reasons, 'duplicate_pair'),
                         [[first['internal_id'], second['internal_id']]])
        produced, log = GEN.produce([first, copied], V1_HASHES)
        self.assertEqual([item['attempt'] for item in log], [0])
        self.assertEqual(produced[1]['params']['reseed_of'], first['seed'])
        self.assertEqual(produced[1]['params']['seed'], first['seed'] + 1)
        injected = self.records + [{**self.records[0], 'case_id': 'c41'}]
        self.assertEqual(named(GEN.dedupe_violations(injected), 'duplicate_pair'),
                         [[self.records[0]['case_id'], 'c41']])

    def test_snapped_checker_put_back_is_rejected(self):
        with mock.patch.object(GEN, 'paint_background', snapped_background):
            with self.assertRaises(GEN.DedupeError) as caught:
                # Keep the v1 anchor so shifted sprites cannot hide a phase collision.
                cases = (pick('F0B0', 'checker', stratum=True)
                         + pick('F1B0', 'checker', stratum=True)
                         + pick('F0B0', 'checker'))
                GEN.produce([{**case, 'late_offset_px': case['shift_px']} for case in cases],
                            V1_HASHES, max_reseeds=3)
        # Every seed of the last case repeats an accepted or a frozen v1 image.
        last = caught.exception.reseed_log[-4:]
        self.assertEqual([item['attempt'] for item in last], [0, 1, 2, 3])
        self.assertEqual(len({item['internal_id'] for item in last}), 1)
        for item in last:
            self.assertTrue(kinds(item['reasons']) <= {
                'duplicate_pair', 'shared_png', 'forbidden_png'}, item)

    def test_early_equal_late_only_in_f0b0(self):
        still = {**pick('F1B0', 'quarry')[0], 'shift_px': 0}
        with self.assertRaises(GEN.DedupeError) as caught:
            GEN.produce([still], V1_HASHES, max_reseeds=1)
        self.assertEqual([kinds(item['reasons']) for item in caught.exception.reseed_log],
                         [{'early_late_equal'}] * 2)
        moved = {'case_id': 'c01', 'cell': 'F0B0', 'early': 'a', 'late': 'b'}
        self.assertEqual(kinds(GEN.dedupe_violations([moved])), {'early_late_differ'})
        self.assertEqual(kinds(GEN.dedupe_violations([moved], {'b'})),
                         {'early_late_differ', 'forbidden_png'})

    def test_exhausted_generate_writes_no_snapshot(self):
        stage = Path(self.tmp.name) / 'exhausted'
        error = GEN.DedupeError('exhausted', [{'attempt': 0}])
        with mock.patch.object(GEN, 'produce', side_effect=error):
            with self.assertRaises(GEN.DedupeError):
                GEN.generate(stage)
        self.assertEqual(list(stage.rglob('*.png')), [])
        self.assertFalse((stage / 'blind-snapshot').exists())
        self.assertTrue(GEN.json.loads(
            (stage / 'private/reseed-log.json').read_bytes())['exhausted'])

    def test_v2_does_not_alter_v1_output(self):
        fresh = load('prepare_stage_a_factorial_heldout.py')
        self.assertEqual(V1.phase_for(20, 0, 'identical'), 3)
        params = next(item for item in fresh.build_plan() if item['internal_id'] == 'm01')
        frozen = next(item for item in V1_RECORDS if item['case_id'] == 'c17')
        self.assertEqual(*(module.render_case(params)[0].tobytes()
                           for module in (fresh, V1)))
        self.assertEqual(GEN.pixel_hash(fresh.render_case(params)[0]), frozen['early'])

    @unittest.skipIf(features.check_feature('zlib_ng'),
                     'frozen v1 PNG hashes need Pillow built with classic zlib')
    def test_render_against_frozen_v1_png_hashes(self):
        freeze = GEN.json.loads(GEN.V1_FREEZE.read_bytes())
        hashes = freeze['blind_snapshot_png_sha256']
        plan = {p['internal_id']: p for p in V1.build_plan()}
        for case in freeze['cases']:
            images = V1.render_case(plan[case['internal_id']])
            for side, image in zip(('early', 'late'), images):
                key = f"{case['opaque_id']}/{side}.png"
                self.assertEqual(V1.sha256_bytes(V1.png_bytes(image)), hashes[key], key)

    def test_v1_reconstruction_rejects_changed_source(self):
        with mock.patch.object(V1, '__file__', __file__):
            with self.assertRaisesRegex(RuntimeError, 'v1 reconstruction source changed'):
                GEN.load_v1_records()

    def test_checker_separation_uses_diagonal_half_period(self):
        first, second = pick('F0B0', 'checker')
        for offset, distance in [((30, 30), 0), ((31, 29), 1), ((32, 30), 2)]:
            with mock.patch.object(GEN, 'phase_xy', side_effect=[(0, 0), offset]):
                pair = GEN.separation(
                    {'params': first, 'early': GEN.draw_background('checker', 0, 0)},
                    {'params': second, 'early': GEN.draw_background('checker', *offset)})
            self.assertEqual(pair['offset_px'], distance)

    def test_paired_positions_and_displacements_match_across_backgrounds(self):
        # Compare every paired trial, including stratum S, in generated pixels.
        cases = GEN.json.loads(
            (self.stage / 'private/verification.json').read_bytes())['cases']
        arms = {cell: [c for c in cases if c['cell'] == cell] for cell in V1.CELLS}

        def mask(case, side):
            path = self.stage / 'private/cases' / case['internal_id'] / f'{side}.png'
            with Image.open(path) as image:
                return bytes(map(GEN.MAPPING.sprite_key, image.get_flattened_data()))

        for index, shift in enumerate((32, -32, 48, -64, -32, 32, -48, 64, 32, -32)):
            with self.subTest(index=index):
                b0, b1 = arms['F1B0'][index], arms['F1B1'][index]
                for moved in (b0, b1):
                    self.assertEqual([t['bbox_dx'] for t in moved['per_tile']], [shift] * 4)
                self.assertTrue(mask(b0, 'early') == mask(b1, 'early'))
                end = mask(b1, 'late')
                for cell, rows in arms.items():
                    self.assertTrue(mask(rows[index], 'late') == end, cell)
                    if cell.startswith('F0'):
                        self.assertTrue(mask(rows[index], 'early') == end, cell)

    def test_b1_late_sprite_and_repaint_masks_match_across_movement(self):
        # Compare the rendered pixels, including clipped and partial rings,
        # independently of the generator's chosen bounds or shift metadata.
        pairs = {}
        for opaque, internal in self.assignment.items():
            path = self.stage / 'private/cases' / internal / 'params.json'
            params = GEN.json.loads(path.read_bytes())
            if not params['background_replaced']:
                continue
            bare = GEN.bare_background(params)
            with Image.open(self.stage / 'blind-snapshot' / opaque / 'late.png') as late:
                sprite = bytes(map(GEN.MAPPING.sprite_key, late.get_flattened_data()))
                diff = ImageChops.difference(bare, late)
                changed = bytes(map(any, diff.get_flattened_data()))
            key = (params['sprite_id'], params['replaced_fraction'])
            pairs.setdefault(key, {})[params['cell']] = (sprite, changed)
        self.assertEqual(len(pairs), 10)
        for key, arms in pairs.items():
            for control, moved in zip(arms['F0B1'], arms['F1B1']):
                self.assertTrue(control == moved, key)

    def test_codec_independent_overlap(self):
        path = self.stage / 'blind-snapshot/c01/early.png'
        other = self.stage / 'alternate.png'
        with Image.open(path) as image:
            image.save(other, compress_level=0)
        self.assertNotEqual(path.read_bytes(), other.read_bytes())
        self.assertEqual(GEN.disk_hash(other), GEN.disk_hash(path))
        self.assertIn('forbidden_png', kinds(GEN.dedupe_violations(
            self.records, {GEN.disk_hash(other)})))

    def test_near_duplicates_reseed_for_both_reasons(self):
        log = GEN.json.loads((self.stage / 'private/reseed-log.json').read_bytes())
        reasons = {r['internal_id']: r['reasons'][0] for r in log['rejections']}
        self.assertEqual(reasons['m07']['offset_px'], 1)
        # Recreate the old near-duplicate with the same sprite position.
        first, second = pick('F0B1', 'quarry')
        second = {**second, 'late_offset_px': first['late_offset_px']}
        _, rejections = GEN.produce([first, second], V1_HASHES)
        self.assertLess(rejections[0]['reasons'][0]['changed_pixel_fraction'],
                        GEN.MIN_CHANGED)
        for pair in self.summary['nearest_early_pairs']:
            self.assertGreaterEqual(pair['changed_pixel_fraction'], GEN.MIN_CHANGED)
            self.assertGreaterEqual(pair['offset_px'], GEN.MIN_OFFSET)

    def test_vacated_pixels_are_in_denominator_and_must_all_change(self):
        params = next(p for p in GEN.RENDER.build_plan(GEN.MASTER_SEED) if p['cell'] == 'F1B1')
        early, late = GEN.render_case(params)
        bare = GEN.bare_background(params)
        report = GEN.verify_case(early, late, params)
        self.assertTrue(report['ok'])
        self.assertEqual(report['replaced_fraction_visible_pixels'],
                         late.width * late.height - V1._key_count(late))
        vacated = []
        for y in range(GEN.TILE_H):
            for x in range(GEN.TILE_W):
                if (GEN.MAPPING.sprite_key(early.getpixel((x, y))) and
                        not GEN.MAPPING.sprite_key(late.getpixel((x, y)))):
                    vacated.append((x, y))
                    self.assertNotEqual(late.getpixel((x, y)), bare.getpixel((x, y)))
        self.assertTrue(vacated)
        point = vacated[0]
        late.putpixel(point, bare.getpixel(point))
        self.assertIn('old background in vacated footprint',
                      GEN.verify_case(early, late, params)['failures'])


if __name__ == '__main__':
    unittest.main()

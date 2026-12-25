"""Seeded held-out factorial generator, pixel verifier, and blind snapshot."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from PIL.PngImagePlugin import PngInfo


def load(name):
    path = Path(__file__).resolve().parents[1] / 'scripts' / name
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GEN = load('prepare_stage_a_factorial_heldout.py')


def case(cell, stratum=False, index=0):
    matches = [
        params for params in GEN.build_plan()
        if params['cell'] == cell and params['stratum'] is stratum
    ]
    return matches[index]


class HeldoutFactorialTests(unittest.TestCase):
    def test_mapping_classes_match_design_table(self):
        expected = {
            (0, False): ('F0B0', 'absent', 'same', 'absent',
                         'insufficient', 'no_semantic_change'),
            (48, False): ('F1B0', 'present', 'same', 'unclear',
                          'insufficient', 'no_semantic_change'),
            (0, True): ('F0B1', 'absent', 'changed', 'absent',
                        'supports', 'story_change'),
            (-64, True): ('F1B1', 'present', 'changed', 'unclear',
                          'supports', 'abstain'),
        }
        for (shift, replaced), row in expected.items():
            got = GEN.MAPPING.build_expectation(shift, replaced)
            self.assertEqual(
                (got['cell'], got['foreground_rearrangement'],
                 got['setting_relation'], got['viewpoint_change'],
                 got['transition_support'], got['expected_class']),
                row,
            )
            self.assertEqual(got['viewpoint_basis'], 'policy_dependent')
            self.assertEqual(got['raw_observation']['status'], 'observed')
            self.assertEqual(got['expected_class'], 'abstain' if row[0] == 'F1B1'
                             else got['expected_class'])

    def test_plan_covers_required_variation(self):
        plan = GEN.build_plan()
        self.assertEqual([params['seed'] for params in plan],
                         [params['seed'] for params in GEN.build_plan()])
        self.assertEqual(len(plan), 40)
        self.assertEqual(len({params['seed'] for params in plan}), 40)
        main = [params for params in plan if not params['stratum']]
        stratum = [params for params in plan if params['stratum']]
        self.assertEqual(len(main), 32)
        self.assertEqual(len(stratum), 8)
        for cell in GEN.CELLS:
            self.assertEqual(sum(params['cell'] == cell for params in main), 8)
            self.assertEqual(sum(params['cell'] == cell for params in stratum), 2)
        sprites = {name for params in plan for name in params['sprite_ids']}
        self.assertGreaterEqual(len(sprites), 4)
        replacement_pairs = {
            params['bg_pair_id'] for params in plan if params['background_replaced']
        }
        self.assertGreaterEqual(len(replacement_pairs), 4)
        shifts = {params['shift_px'] for params in plan if params['cell'][1] == '1'}
        self.assertTrue({32, -32, 48, -48, 64, -64} <= shifts)
        self.assertTrue(all(params['shift_px'] == 0
                            for params in plan if params['cell'][1] == '0'))
        fractions = {params['replaced_fraction']
                     for params in plan if params['background_replaced']}
        self.assertGreaterEqual(len(fractions), 4)
        self.assertTrue(all(params['replaced_fraction'] == 0
                            for params in plan if not params['background_replaced']))

    def test_generator_is_deterministic_given_seed(self):
        params = case('F1B0')
        first = GEN.png_bytes(GEN.render_case(params)[1])
        second = GEN.png_bytes(GEN.render_case(params)[1])
        self.assertEqual(first, second)
        changed = dict(params)
        changed['seed'] = params['seed'] + 99
        self.assertNotEqual(GEN.png_bytes(GEN.render_case(changed)[1]), first)

    def test_f0_foreground_region_is_byte_identical(self):
        unchanged = case('F0B0')
        early, late = GEN.render_case(unchanged)
        self.assertEqual(early.tobytes(), late.tobytes())
        replaced = case('F0B1')
        early, late = GEN.render_case(replaced)
        self.assertEqual(GEN.CHECK.keyed_records(early), GEN.CHECK.keyed_records(late))
        self.assertNotEqual(early.tobytes(), late.tobytes())
        report = GEN.CHECK.verify_case(early, late, replaced)
        self.assertTrue(report['ok'], report['failures'])
        self.assertEqual(report['max_displacement_error_px'], 0)
        varied = case('F0B1', stratum=True)
        early, late = GEN.render_case(varied)
        self.assertEqual(GEN.CHECK.keyed_records(early), GEN.CHECK.keyed_records(late))
        varied_report = GEN.CHECK.verify_case(early, late, varied)
        self.assertTrue(varied_report['ok'], varied_report['failures'])

    def test_f1_shift_equals_params(self):
        for cell, stratum in (('F1B0', False), ('F1B1', False), ('F1B1', True)):
            params = case(cell, stratum=stratum)
            self.assertNotEqual(params['shift_px'], 0)
            early, late = GEN.render_case(params)
            report = GEN.CHECK.verify_case(early, late, params)
            self.assertTrue(report['ok'], report['failures'])
            self.assertEqual(report['max_displacement_error_px'], 0)
            for tile in report['per_tile']:
                self.assertEqual(tile['centroid_dx'], params['shift_px'])
                self.assertEqual(tile['centroid_dy'], 0)
                self.assertEqual(tile['bbox_dx'], params['shift_px'])
                self.assertEqual(tile['bbox_dy'], 0)
            self.assertNotEqual(GEN.CHECK.keyed_records(early),
                                GEN.CHECK.keyed_records(late))

    def test_verifier_rejects_deliberate_misshift(self):
        params = case('F1B0')
        self.assertEqual(params['shift_px'], 32)
        early, late = GEN.render_case(params)
        self.assertTrue(GEN.CHECK.verify_case(early, late, params)['ok'])
        within = dict(params)
        within['shift_px'] = 34
        boundary = GEN.CHECK.verify_case(*GEN.render_case(within), params)
        self.assertTrue(boundary['ok'], boundary['failures'])
        self.assertEqual(boundary['max_displacement_error_px'], 2)
        beyond = dict(params)
        beyond['shift_px'] = 35
        rejected = GEN.CHECK.verify_case(*GEN.render_case(beyond), params)
        self.assertFalse(rejected['ok'])
        self.assertGreater(rejected['max_displacement_error_px'], 2)
        fraction_lie = dict(case('F0B1'))
        fraction_lie['replaced_fraction'] = 0.0
        early, late = GEN.render_case(case('F0B1'))
        fraction_report = GEN.CHECK.verify_case(early, late, fraction_lie)
        self.assertFalse(fraction_report['ok'])
        self.assertGreater(fraction_report['replaced_fraction_error'], 0.02)

    def test_blind_snapshot_has_no_forbidden_strings_or_files(self):
        first = case('F0B0')
        second = case('F1B1', stratum=True)
        rendered = {}
        for params in (first, second):
            early, late = GEN.render_case(params)
            rendered[params['internal_id']] = {'early': early, 'late': late}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'blind-snapshot'
            assignment = GEN.write_blind_snapshot(rendered, root, GEN.PERMUTATION_SEED)
            self.assertEqual(GEN.CHECK.snapshot_violations(root), [])
            self.assertEqual(set(assignment['opaque_to_internal']), {'c01', 'c02'})
            for path in root.rglob('*.png'):
                self.assertEqual(png_text(path), [])
            planted = root / 'c01' / 'params.json'
            planted.write_text('{"cell":"F0B0","seed":1,"foreground":"present"}\n')
            self.assertTrue(GEN.CHECK.snapshot_violations(root))
            planted.unlink()
            self.assertEqual(GEN.CHECK.snapshot_violations(root), [])
            image = Image.open(root / 'c01' / 'early.png')
            info = PngInfo()
            info.add_text('Comment', 'F0B0 foreground seed')
            image.save(root / 'c01' / 'early.png', pnginfo=info)
            text_hits = GEN.CHECK.snapshot_violations(root)
            self.assertTrue(any('text chunk' in item for item in text_hits))
            self.assertTrue(any('f0b0' in item for item in text_hits))


def png_text(path):
    return GEN.CHECK.png_text_chunk_payloads(path.read_bytes())


if __name__ == '__main__':
    unittest.main()

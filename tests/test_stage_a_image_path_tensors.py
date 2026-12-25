"""Sanity checks for the weight-free image-path tensor measurement."""
import array
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import check_stage_a_image_path_tensors as check


CONFIG = {
    'patch_size': 16,
    'merge_size': 2,
    'temporal_patch_size': 2,
    'image_mean': [0.5, 0.5, 0.5],
    'image_std': [0.5, 0.5, 0.5],
    'resample': 3,
    'size': {'longest_edge': 16777216, 'shortest_edge': 65536},
}


class ImagePathTensorTests(unittest.TestCase):
    def setUp(self):
        self.spec = check.processor_spec(CONFIG)

    def test_resize_keeps_a_48px_shift_at_three_patches(self):
        self.assertEqual((self.spec['resized_h'], self.spec['resized_w']), (544, 960))
        self.assertEqual(self.spec['grid_thw'], [1, 34, 60])
        self.assertEqual(self.spec['patch_length'], 1536)
        self.assertEqual(self.spec['shift_processed_px'], 48.0)
        self.assertEqual(self.spec['shift_patches'], 3.0)
        self.assertEqual(self.spec['resize_branch'], 'factor_round')

    def test_identical_inputs_exactly_zero_delta(self):
        image = Image.new('RGB', (960, 540), (12, 40, 90))
        first = check.process_image(image, self.spec)
        second = check.process_image(image, self.spec)
        self.assertEqual(first, second)
        metrics = check.diff_metrics(
            first, second, self.spec['patch_length'],
            {'strict': check.STRICT, 'one_over_255': check.CODE})
        self.assertEqual(metrics['l1_mean'], 0.0)
        self.assertEqual(metrics['l2'], 0.0)
        self.assertEqual(metrics['max_abs'], 0.0)
        self.assertEqual(metrics['changed_patch_index']['strict'], [])
        self.assertEqual(metrics['changed_patch_index']['one_over_255'], [])

    def test_different_tensors_nonzero_delta(self):
        left = array.array('f', [0.0, 0.0, 0.0, 0.0])
        right = array.array('f', [0.0, 0.0, 0.0, 0.5])
        metrics = check.diff_metrics(
            left, right, 2, {'strict': check.STRICT, 'one_over_255': check.CODE})
        self.assertGreater(metrics['l1_mean'], 0.0)
        self.assertGreater(metrics['l2'], 0.0)
        self.assertGreater(metrics['max_abs'], 0.0)
        self.assertEqual(metrics['changed_patch_index']['strict'], [1])
        self.assertEqual(metrics['changed_patch_index']['one_over_255'], [1])

    def test_synthetic_48px_shift_survives_to_patch_grid(self):
        def paint(shift):
            image = Image.new('RGB', (960, 540), (0, 0, 0))
            draw = ImageDraw.Draw(image)
            for origin_x in (0, 480):
                for origin_y in (0, 270):
                    draw.rectangle(
                        (origin_x + 64 + shift, origin_y + 64,
                         origin_x + 127 + shift, origin_y + 127),
                        fill=(255, 0, 0))
            return image

        left = check.process_image(paint(0), self.spec)
        right = check.process_image(paint(48), self.spec)
        metrics = check.diff_metrics(
            left, right, self.spec['patch_length'],
            {'strict': check.STRICT, 'one_over_255': check.CODE})
        self.assertGreater(metrics['max_abs'], 0.25)
        cells = {check.cell(index, self.spec)
                 for index in metrics['changed_patch_index']['one_over_255']}
        left_cols = {col for row, col in cells if row < self.spec['half_h'] and col < self.spec['half_w']}
        self.assertTrue({4, 5, 6, 8, 9, 10}.issubset(left_cols))
        self.assertNotIn(20, left_cols)
        summary = check.summarize_cells(
            metrics['changed_patch_index']['one_over_255'], self.spec)
        self.assertEqual(summary['quadrants_with_change'], 4)
        self.assertGreaterEqual(summary['min_quadrant_x_span'], 3)
        raw = check.raw_pair(paint(0), paint(48), self.spec)
        label = check.verdict(
            list(cells), [tuple(item) for item in raw['projected_patch_cells']],
            metrics['max_abs'], summary['quadrants_with_change'],
            summary['min_quadrant_x_span'])
        self.assertEqual(label, 'survives clearly')

    def test_verdict_vanishes_without_a_processed_difference(self):
        self.assertEqual(check.verdict([], [(0, 0)], 1.0, 4, 3), 'vanishes')
        self.assertEqual(check.verdict([(0, 0)], [(0, 0)], check.CODE, 4, 3), 'vanishes')


if __name__ == '__main__':
    unittest.main()

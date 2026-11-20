import copy
import unittest

from aegis360.stage_a_six_row_receipt import validate_receipt


class SixRowReceiptTests(unittest.TestCase):
    def setUp(self):
        self.hashes = [str(i) * 64 for i in range(1, 7)]
        self.receipt = dict(
            schema_version='aegis360.stage-a-six-row-input-receipt.v1',
            image_count=6, image_sha256s=self.hashes.copy(),
            image_grids_thw=[[1, 20, 32] for _ in range(6)],
            per_image_visual_tokens=[160] * 6, visual_token_count=960,
            input_token_count=1100, pixel_tensor_shape=[3840, 1536],
            image_token_id=151655, spatial_merge_size=2,
        )

    def test_six_distinct_and_repeated_static_images(self):
        validate_receipt(self.receipt, self.hashes)
        self.receipt['image_sha256s'] = [self.hashes[0]] * 6
        validate_receipt(self.receipt, [self.hashes[0]] * 6)

    def test_center_pair_only_is_rejected_even_with_consistent_tokens(self):
        self.receipt.update(image_count=2, image_sha256s=self.hashes[2:4],
                            image_grids_thw=[[1, 20, 32]] * 2,
                            per_image_visual_tokens=[160] * 2, visual_token_count=320)
        with self.assertRaises(ValueError):
            validate_receipt(self.receipt, self.hashes)

    def test_mutations_rejected(self):
        changes = [
            ('image_sha256s', list(reversed(self.hashes))),
            ('image_count', True), ('image_grids_thw', [[0, 20, 32]] * 6),
            ('image_grids_thw', [[1, 21, 31]] * 6),
            ('per_image_visual_tokens', [True] * 6),
            ('visual_token_count', 959), ('input_token_count', 959),
            ('pixel_tensor_shape', []), ('spatial_merge_size', 0),
            ('unexpected', 'field'),
        ]
        for field, value in changes:
            with self.subTest(field=field):
                receipt = copy.deepcopy(self.receipt)
                receipt[field] = value
                with self.assertRaises(ValueError):
                    validate_receipt(receipt, self.hashes)


if __name__ == '__main__':
    unittest.main()

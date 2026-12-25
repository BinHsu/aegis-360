"""Discriminating failure checks for the bounded pixel evidence auditor."""
import copy
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'scripts/audit_stage_a_pixel_parity_v2.py'
spec = importlib.util.spec_from_file_location('pixel_audit_v2', path)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PixelReceiptTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {'rows': [{'index': i, 'calibration': i == 7}
                                  for i in range(1, 8)],
                         'shape_per_image': [2040, 1536], 'grid_per_image': [1, 34, 60]}
        self.result = {'rows': [{'index': i} for i in range(1, 8)]}
        self.status = {'state': 'completed', 'returncode': 0,
                       'monitor_stop_reason': None, 'manifest_sha256': 'frozen'}

    def test_complete_receipt_is_eligible_for_numeric_comparison(self):
        audit.validate_receipt(self.manifest, self.status, self.result, 'frozen')

    def test_empty_matching_lists_are_not_coverage(self):
        self.manifest['rows'] = []
        self.result['rows'] = []
        with self.assertRaises(ValueError):
            audit.validate_receipt(self.manifest, self.status, self.result, 'frozen')

    def test_monitor_failure_cannot_hide_behind_completed(self):
        for field, value in [('returncode', 1), ('monitor_stop_reason', 'rss'),
                             ('wall_timeout', True), ('manifest_sha256', 'changed')]:
            with self.subTest(field=field):
                status = {**self.status, field: value}
                with self.assertRaises(ValueError):
                    audit.validate_receipt(self.manifest, status, self.result, 'frozen')

    def test_duplicated_row_cannot_replace_missing_row(self):
        self.result['rows'][5] = copy.copy(self.result['rows'][0])
        with self.assertRaises(ValueError):
            audit.validate_receipt(self.manifest, self.status, self.result, 'frozen')


if __name__ == '__main__':
    unittest.main()

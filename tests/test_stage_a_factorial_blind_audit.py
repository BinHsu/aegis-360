import copy
import json
from pathlib import Path
import unittest

from scripts.audit_stage_a_factorial_blind_review import compare


class BlindAuditTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.vectors = json.loads((root/'docs/experiments/stage-a-foreground-factorial-freeze-v1.json').read_text())['author_vectors']
        self.raw = {k:dict(v['expected_fields']) for k,v in self.vectors.items()}
        for raw in self.raw.values():
            raw.setdefault('transition_support','contradicts')

    def test_expected_vectors_pass(self):
        self.assertEqual(compare(json.dumps(self.raw), self.vectors)['state'], 'pass')

    def test_setting_conditioned_suppression_is_rejected(self):
        bad = copy.deepcopy(self.raw)
        bad['A']['foreground_rearrangement'] = 'absent'
        report = compare(json.dumps(bad), self.vectors)
        self.assertEqual(report['state'], 'reject')
        self.assertEqual(report['cases']['A']['observed_class'], 'story_change')
        self.assertIn('foreground_rearrangement',report['cases']['A']['field_mismatches'])

    def test_ambiguous_field_rejected_even_when_class_matches(self):
        self.raw['A']['foreground_rearrangement'] = 'unclear'
        report = compare(json.dumps(self.raw),self.vectors)
        self.assertEqual(report['cases']['A']['observed_class'], 'abstain')
        self.assertEqual(report['cases']['A']['state'], 'reject')

    def test_missing_case_and_duplicate_key_rejected(self):
        del self.raw['D']
        with self.assertRaisesRegex(ValueError,'case'):
            compare(json.dumps(self.raw),self.vectors)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            compare('{"A":{},"A":{}}',self.vectors)


if __name__ == '__main__':
    unittest.main()

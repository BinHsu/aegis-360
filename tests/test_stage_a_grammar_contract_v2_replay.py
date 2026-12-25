"""Audit logic for the native v2 grammar replay, and its checked-in evidence."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import replay_stage_a_grammar_contract_v2 as replay


class GrammarContractV2ReplayTests(unittest.TestCase):
    def setUp(self):
        self.plan = replay.prepare_plan()
        self.evidence = json.loads(replay.EVIDENCE.read_text())

    def row(self, evidence, name, contract='v2'):
        return next(r for r in evidence['results']
                    if (r['contract'], r['case']) == (contract, name))

    def test_checked_in_evidence_passes_the_audit(self):
        self.assertEqual(replay.audit(self.plan, self.evidence), self.evidence['audit'])
        self.assertEqual(self.evidence['run']['returncode'], 0)

    def test_evidence_matches_current_sources_and_has_no_absolute_path(self):
        recorded = {**self.evidence['build']['source_sha256'], **self.evidence['inputs_sha256']}
        for name, digest in recorded.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)
        engine = self.evidence['build']['engine_tree_sha256']
        for part in ('MLXCXGrammar', 'MLXGuidedGeneration'):
            self.assertEqual(engine['replay/' + part], engine['adapter/' + part])
        text = replay.EVIDENCE.read_text()
        for absolute in ('/Users/', '/Volumes/', '/private/'):
            self.assertNotIn(absolute, text)

    def test_plan_covers_every_field_value_pair(self):
        accepted = [json.loads(c['text']) for c in self.plan['cases']
                    if c['name'].startswith('pair_') and c['expected']]
        self.assertEqual(len(accepted), 30)
        for field in replay.WIRE_FIELDS:
            for value in replay.VALUES[field]:
                self.assertTrue(any(d[field] == value for d in accepted))
        for case in self.plan['cases']:
            if case['expected'] is not None:
                self.assertEqual(case['expected'], case['binder_accepts'], case['name'])

    def test_audit_catches_each_wrong_verdict(self):
        for name in ('all_weak', 'status_observed_first', 'trailing_text', 'after_weak_first_observed'):
            changed = copy.deepcopy(self.evidence)
            row = self.row(changed, name)
            row['accepted'] = row['fast_forward_accepted'] = not row['accepted']
            with self.subTest(name), self.assertRaisesRegex(ValueError, 'native replay mismatch'):
                replay.audit(self.plan, changed)
        changed = copy.deepcopy(self.evidence)
        self.row(changed, 'all_weak')['fast_forward_accepted'] = False
        with self.assertRaisesRegex(ValueError, 'fast-forward changes'):
            replay.audit(self.plan, changed)

    def test_audit_catches_a_v2_mask_wiped_like_v1(self):
        def probe(evidence, contract, name):
            return next(p for p in evidence['probes']
                        if (p['contract'], p['probe']) == (contract, name))
        for field in replay.WIRE_FIELDS[1:]:
            changed = copy.deepcopy(self.evidence)
            wiped = probe(changed, 'v1', 'abstain/' + field)
            probe(changed, 'v2', 'wire/' + field).update(
                allowed_tokens=wiped['allowed_tokens'], allowed_count=wiped['allowed_count'])
            with self.subTest(field), self.assertRaisesRegex(ValueError, 'wrong next values'):
                replay.audit(self.plan, changed)

    def test_audit_catches_missing_rows_and_foreign_tokens(self):
        changed = copy.deepcopy(self.evidence)
        changed['results'].pop()
        with self.assertRaisesRegex(ValueError, 'missing or duplicate'):
            replay.audit(self.plan, changed)
        self.assertEqual(replay.reachable('activity_relation', ['s', 'cha', 'unclear"']),
                         {'same', 'changed', 'unclear'})
        for foreign in ('maybe', ''):
            with self.assertRaisesRegex(ValueError, 'non-enum token'):
                replay.reachable('activity_relation', [foreign])


if __name__ == '__main__':
    unittest.main()

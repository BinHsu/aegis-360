"""Finite parsed-language oracle for the actual native-emitted union schema."""
import copy
import itertools
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))
from aegis360.sparse_story_semantics import ABSTENTION, FIELDS, VALUES, validate_raw_observation
from audit_stage_a_grammar_replay import accepts, validate_results


class ObservationGrammarTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / 'docs/experiments/stage-a-grammar-compiled-v1.json').read_text())

    def test_complete_finite_language(self):
        count = valid_count = 0
        for values in itertools.product(*(sorted(VALUES[field]) for field in FIELDS)):
            document = dict(zip(FIELDS, values))
            try:
                validate_raw_observation(document)
                valid = True
            except ValueError:
                valid = False
            self.assertEqual(accepts(self.schema, document), valid)
            count += 1
            valid_count += valid
        self.assertEqual((count, valid_count), (118098, 59050))

    def test_closed_shape_and_values(self):
        observed = {**ABSTENTION, 'status': 'observed'}
        self.assertTrue(accepts(self.schema, observed))
        self.assertTrue(accepts(self.schema, ABSTENTION))
        self.assertFalse(accepts(self.schema, {**observed, 'extra': 'forbidden'}))
        for field in FIELDS:
            missing = dict(observed)
            del missing[field]
            self.assertFalse(accepts(self.schema, missing))
            for invalid in ['outside-enum', None, 1, True]:
                self.assertFalse(accepts(self.schema, {**observed, field: invalid}))

    def test_oracle_detects_removed_observed_option(self):
        mutated = copy.deepcopy(self.schema)
        branch = next(b for b in mutated['anyOf'] if b['properties']['status']['const'] == 'observed')
        branch['properties']['activity_relation']['enum'].remove('changed')
        valid = {**ABSTENTION, 'status': 'observed', 'activity_relation': 'changed'}
        validate_raw_observation(valid)
        self.assertTrue(accepts(self.schema, valid))
        self.assertFalse(accepts(mutated, valid))

    def test_oracle_detects_relaxed_abstention(self):
        mutated = copy.deepcopy(self.schema)
        branch = next(b for b in mutated['anyOf'] if b['properties']['status']['const'] == 'abstain')
        branch['properties']['activity_relation'] = {'enum': ['same', 'unclear']}
        invalid = {**ABSTENTION, 'activity_relation': 'same'}
        with self.assertRaises(ValueError):
            validate_raw_observation(invalid)
        self.assertFalse(accepts(self.schema, invalid))
        self.assertTrue(accepts(mutated, invalid))

    def test_replay_audit_rejects_old_structural_false_positive(self):
        invalid = {**ABSTENTION, 'activity_relation': 'same'}
        extra = {**ABSTENTION, 'extra': 'forbidden'}
        cases = [{'name': 'exact_failed_8b_stdout', 'text': json.dumps(invalid), 'expected': False},
                 {'name': 'extra_field', 'text': json.dumps(extra), 'expected': False}]
        rows = [{'schema': schema, 'case': case['name'],
                 'accepted': schema == 'original' and case['name'] == 'exact_failed_8b_stdout'}
                for schema in ['original', 'compiled'] for case in cases]
        result = {'compiled_schema': json.dumps(self.schema), 'results': rows}
        self.assertEqual(validate_results(cases, result)['state'], 'pass')
        next(r for r in rows if r['schema'] == 'original' and r['case'] == 'extra_field')['accepted'] = True
        with self.assertRaisesRegex(ValueError, 'original structural mismatch'):
            validate_results(cases, result)

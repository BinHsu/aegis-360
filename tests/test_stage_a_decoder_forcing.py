"""Sanity checks for the offline grammar-choice replay."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import check_stage_a_decoder_forcing as check


VALUES = ('present', 'absent', 'unclear')


def candidate(token_id, fragment, score):
    return {
        'token_id': token_id, 'token_fragment': fragment,
        'raw_score': score, 'masked_score': score,
    }


class DecoderForcingTests(unittest.TestCase):
    def test_forced_mask_is_not_a_free_choice(self):
        forced = check.analyze_candidates(
            [candidate(151645, '<|im_end|>', 33.0)], VALUES)
        self.assertTrue(forced['forced_mask'])
        self.assertFalse(forced['real_choice'])
        self.assertEqual(forced['kind'], 'forced_mask')

    def test_two_enum_tokens_are_a_free_choice_with_margin(self):
        free = check.analyze_candidates([
            candidate(3435, 'abs', 20.75),
            candidate(28744, 'present', 19.625),
            candidate(370, 'ab', 18.75),
        ], VALUES)
        self.assertTrue(free['real_choice'])
        self.assertFalse(free['forced_mask'])
        self.assertEqual(free['chosen_value'], 'absent')
        self.assertAlmostEqual(free['margin_to_other_enum'], 1.125)
        self.assertEqual(free['enums_absent_from_top'], ['unclear'])

    def test_capped_top5_with_one_enum_is_not_called_forced(self):
        capped = check.analyze_candidates([
            candidate(1, 'same', 30.0),
            candidate(2, 's', 20.0),
            candidate(3, 'sam', 19.0),
            candidate(4, 'sa', 18.0),
            candidate(5, ' ', 17.0),
        ], ('same', 'changed', 'unclear'))
        self.assertFalse(capped['forced_mask'])
        self.assertFalse(capped['real_choice'])
        self.assertEqual(capped['kind'], 'single_enum_in_capped_top5')

    def test_equal_scores_differ_from_shared_argmax(self):
        left = check.analyze_candidates([
            candidate(10, 'abs', 20.0),
            candidate(11, 'present', 19.0),
        ], VALUES)
        same = check.analyze_candidates([
            candidate(10, 'abs', 20.0),
            candidate(11, 'present', 19.0),
        ], VALUES)
        shifted = check.analyze_candidates([
            candidate(10, 'abs', 20.5),
            candidate(11, 'present', 18.0),
        ], VALUES)
        other = check.analyze_candidates([
            candidate(11, 'present', 21.0),
            candidate(10, 'abs', 19.0),
        ], VALUES)
        self.assertEqual(check.compare_samples(left, same)['relation'], 'distributions_equal')
        self.assertEqual(
            check.compare_samples(left, shifted)['relation'],
            'argmax_coincides_scores_differ')
        self.assertEqual(check.compare_samples(left, other)['relation'], 'argmax_differs')

    def test_abstain_constant_is_not_a_sampled_choice(self):
        records = [{
            'field': 'foreground_rearrangement',
            'token_index': 87,
            'bias_zone': 'none',
            'prefix_tail': '"viewpoint_change": "unclear",\n  "foreground_rearrangement":',
            'candidates': [candidate(330, ' "', 16.0)],
        }]
        report = check.field_report(
            records, 'foreground_rearrangement', VALUES, 'unclear', 'unclear', 'abstain')
        self.assertFalse(report['value_sampled'])
        self.assertTrue(report['grammar_forced_const'])
        self.assertFalse(report['real_choice'])
        self.assertEqual(report['kind'], 'fast_forward_const')


if __name__ == '__main__':
    unittest.main()

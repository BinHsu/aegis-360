import unittest
from aegis360.stage_a_qwen_narrow_binder import bind_narrow_center


class NarrowBinderTest(unittest.TestCase):
    def test_complete_matrix(self):
        expected = {
            ('same', 'absent'): 'no_semantic_change',
            ('changed', 'absent'): 'story_change',
            ('unclear', 'absent'): 'abstain',
            ('same', 'present'): 'capture_artifact',
            ('changed', 'present'): 'capture_artifact',
            ('unclear', 'present'): 'capture_artifact',
            ('same', 'unclear'): 'abstain',
            ('changed', 'unclear'): 'abstain',
            ('unclear', 'unclear'): 'abstain',
        }
        for (relation, artifact), label in expected.items():
            with self.subTest(relation=relation, artifact=artifact):
                actual = bind_narrow_center(
                    ('{"center_relation":"%s"}' % relation).encode(),
                    ('{"capture_artifact":"%s"}' % artifact).encode())
                self.assertEqual(actual, label)

    def test_rejects_invalid_payloads(self):
        valid_relation = b'{"center_relation":"same"}'
        valid_artifact = b'{"capture_artifact":"absent"}'
        for bad in (b'', b'[]', b'{"center_relation":"same","extra":0}',
                    b'{"center_relation":"same","center_relation":"changed"}',
                    b'{"center_relation":"yes"}', b'NaN'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bind_narrow_center(bad, valid_artifact)
        with self.assertRaises(ValueError):
            bind_narrow_center(valid_relation, b'{"capture_artifact":"maybe"}')


if __name__ == '__main__':
    unittest.main()

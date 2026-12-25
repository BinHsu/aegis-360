"""The held-out freeze verifier recomputes hashes and rejects tampered inputs."""

import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
import unittest


def load():
    path = (Path(__file__).resolve().parents[1]
            / 'scripts/verify_stage_a_factorial_heldout_freeze.py')
    spec = importlib.util.spec_from_file_location('heldout_freeze', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FREEZE = load()

# Only an absent external data root skips. With the root mounted, missing or
# damaged frozen artifacts must still fail.
DATA_ROOT = FREEZE.STAGE.parents[1]
needs_data_root = unittest.skipUnless(
    os.path.isdir(DATA_ROOT), f'external data root {DATA_ROOT} is not mounted')


class HeldoutFreezeTests(unittest.TestCase):
    @needs_data_root
    def test_verifier_recomputes_hashes_and_run_order(self):
        document = FREEZE.verify()
        self.assertEqual(document['status'], 'frozen_unrun')
        self.assertEqual(document['exclusions'], [])
        self.assertEqual(document['acceptance_authority'], False)
        self.assertEqual(document['model_calls'], 0)
        self.assertEqual(len(document['primary_set']), 32)
        self.assertEqual(len(document['stratum_s']), 8)
        self.assertEqual(len(document['blind_snapshot_png_sha256']), 80)
        order = document['run_order']
        self.assertIsInstance(order['seed'], int)
        self.assertEqual(
            [item['opaque_id'] for item in order['order']],
            FREEZE.shuffled_ids(order['seed']),
        )
        self.assertEqual(len(order['order']), 40)
        self.assertTrue(any(item['kind'] == 'stratum_s' for item in order['order']))
        self.assertTrue(any(item['in_h1_h3_decision'] is False for item in order['order']))
        self.assertEqual(
            FREEZE.SEAL_PATH.read_text().strip(),
            __import__('hashlib').sha256(FREEZE.FREEZE_PATH.read_bytes()).hexdigest(),
        )

    @needs_data_root
    def test_one_png_byte_fails_the_verifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'blind-snapshot'
            shutil.copytree(FREEZE.SNAPSHOT, copy)
            target = copy / 'c01' / 'early.png'
            original = target.read_bytes()
            flipped = bytearray(original)
            flipped[0] ^= 0x01
            self.assertNotEqual(bytes(flipped), original)
            target.write_bytes(flipped)
            with self.assertRaises(FREEZE.FreezeError):
                FREEZE.verify(snapshot_dir=copy)

    def test_mapping_byte_fails_the_verifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            tampered = Path(tmp) / 'mapping.py'
            original = FREEZE.MAPPING.read_bytes()
            flipped = bytearray(original)
            flipped[-2] ^= 0x01
            self.assertNotEqual(bytes(flipped), original)
            tampered.write_bytes(flipped)
            with self.assertRaises(FREEZE.FreezeError):
                FREEZE.verify(mapping_path=tampered)

    def test_run_order_is_the_recorded_seed_not_a_second_draw(self):
        document = FREEZE.load_json(FREEZE.FREEZE_PATH)
        seed = document['run_order']['seed']
        again = document['run_order']['order']
        self.assertEqual(
            [item['opaque_id'] for item in again],
            FREEZE.shuffled_ids(seed),
        )
        other = FREEZE.shuffled_ids(seed + 1)
        self.assertNotEqual([item['opaque_id'] for item in again], other)


if __name__ == '__main__':
    unittest.main()

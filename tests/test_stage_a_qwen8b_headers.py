import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from prepare_stage_a_qwen8b_runtime import tensor_header


class HeaderTests(unittest.TestCase):
    def check_header(self, header, payload=b'12345678'):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'model.safetensors'
            raw = json.dumps(header).encode()
            path.write_bytes(struct.pack('<Q', len(raw)) + raw + payload)
            return tensor_header(path)

    def test_valid(self):
        self.assertEqual(self.check_header({'x': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]}}), {'x'})

    def test_wrong_size(self):
        with self.assertRaisesRegex(ValueError, 'size mismatch'):
            self.check_header({'x': {'dtype': 'F32', 'shape': [1], 'data_offsets': [0, 8]}})

    def test_overlap(self):
        tensor = {'dtype': 'F32', 'shape': [1], 'data_offsets': [0, 4]}
        with self.assertRaisesRegex(ValueError, 'overlap'):
            self.check_header({'x': tensor, 'y': tensor})

    def test_truncation(self):
        with self.assertRaisesRegex(ValueError, 'payload size'):
            self.check_header({'x': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]}}, b'1234')

"""Discriminate early blind/schedule refusal before native setup."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'


class OcclusionPrerequisiteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        sys.path.insert(0, str(SCRIPTS))
        self.addCleanup(lambda: sys.path.remove(str(SCRIPTS)))
        spec = importlib.util.spec_from_file_location('occlusion_under_test', SCRIPTS/'run_stage_a_qwen4b_repaired_control.py')
        self.runner = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.runner)
        self.runner.REPO = self.root/'repo'; self.runner.STAGE = self.root/'controls'
        self.runner.RUNS = self.runner.STAGE/'runs'; self.runner.FROZEN = self.root/'freeze.json'
        self.runner.ROOT = self.root
        parity = self.root/'build/stage-a-pixel-parity-v2/audit.json'
        parity.parent.mkdir(parents=True)
        parity.write_bytes(b'{"state":"pass"}')
        docs = self.runner.REPO/'docs/experiments'; docs.mkdir(parents=True)
        self.runner.STAGE.mkdir()
        digest = lambda data: hashlib.sha256(data).hexdigest()
        for name in ('stage-a-qwen-model-v1-manifest','stage-a-frozen-prompt-manifest-v1'):
            (docs/f'{name}.json').write_bytes(b'{}')
        controls = json.dumps({'cases':[{'case':'static'},{'case':'scene'}]}).encode()
        (self.runner.STAGE/'manifest.json').write_bytes(controls)
        blind = b'{"state":"pass"}'; (self.runner.STAGE/'blind-review.json').write_bytes(blind)
        self.runner.FROZEN.write_text(json.dumps(dict(pixel_audit_sha256=digest(parity.read_bytes()),source_sha256={}, controls_manifest_sha256=digest(controls), model_manifest_sha256=digest(b'{}'),prompt_manifest_sha256=digest(b'{}'),blind_review_sha256=digest(blind),call_sequence=[['static','first'],['scene','first'],['static','repeat'],['scene','repeat']])))

    def refuse(self, case, serial, message):
        with patch.object(sys,'argv',['runner',case,serial]):
            with self.assertRaisesRegex(SystemExit,message): self.runner.main()
        self.assertFalse((self.runner.RUNS/case/serial).exists())

    def result(self, case, serial, state):
        p=self.runner.RUNS/case/serial;p.mkdir(parents=True)
        (p/'result.json').write_text(json.dumps({'state':state}))

    def test_scene_cannot_run_before_static(self):
        self.refuse('scene','first','prerequisite control has not passed')

    def test_static_repeat_cannot_bypass_failed_scene(self):
        self.result('static','first','pass');self.result('scene','first','reject')
        self.refuse('static','repeat','prerequisite control has not passed')

    def test_blind_result_mutation_blocks_even_probe(self):
        (self.runner.STAGE/'blind-review.json').write_text('{"state":"reject"}')
        self.refuse('static','probe','blind review prerequisite failed')

    def test_pixel_rejection_blocks_even_probe(self):
        (self.root/'build/stage-a-pixel-parity-v2/audit.json').write_text('{"state":"reject"}')
        self.refuse('static','probe','pixel prerequisite changed')

"""8B inference must not bypass a failed or substituted load result."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


class LoadPrerequisiteTests(unittest.TestCase):
    def setUp(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        sys.path.insert(0, str(scripts))
        self.addCleanup(lambda: sys.path.remove(str(scripts)))
        spec = importlib.util.spec_from_file_location('qwen8b_test', scripts / 'run_stage_a_qwen8b_control.py')
        self.runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.runner)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.runner.ROOT = Path(tmp.name)
        self.runner.FROZEN = Path(tmp.name) / 'freeze.json'
        self.result = Path(tmp.name) / 'build/stage-a-qwen8b-load-v1/runs/static/first/result.json'
        self.result.parent.mkdir(parents=True)

    def refuse(self, message):
        with patch.object(sys, 'argv', ['runner', 'static', 'probe']):
            with self.assertRaisesRegex(SystemExit, message):
                self.runner.main()

    def test_missing_load(self):
        self.refuse('prerequisite has not passed')

    def test_failed_load(self):
        self.result.write_text('{"state":"invalid"}')
        self.refuse('prerequisite has not passed')

    def test_substituted_pass(self):
        self.result.write_text('{"state":"pass","freeze_sha256":"other"}')
        self.runner.FROZEN.write_text(json.dumps({'load_result_sha256': '0'*64, 'load_freeze_sha256': '0'*64}))
        self.refuse('lineage changed')

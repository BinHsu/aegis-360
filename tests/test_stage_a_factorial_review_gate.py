import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import run_stage_a_factorial_blind_review as runner


class ReviewApprovalGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        image = self.root/'image.png'
        image.write_bytes(b'\x89PNG\r\n\x1a\n')
        self.request = dict(account='example-account@example.invalid',
            model='grok-4.7[context=256k,reasoning_effort=high,fast=true]',
            tool_policy='ask mode; reject every permission request; no client terminal or filesystem',
            prompt='synthetic test only', run_name='run', images=[
                dict(label=f'case-{c}-{s}',path=str(image),bytes=8,
                     sha256=hashlib.sha256(image.read_bytes()).hexdigest())
                for c in 'ABCD' for s in ('before','after')])
        environment = patch.dict(os.environ, AEGIS_CURSOR_ACP_ACCOUNT=self.request['account'])
        environment.start()
        self.addCleanup(environment.stop)
        digest = hashlib.sha256(json.dumps(self.request,sort_keys=True,
            separators=(',',':')).encode()).hexdigest()
        self.manifest = self.root/'manifest.json'
        self.manifest.write_text(json.dumps(dict(request=self.request,request_sha256=digest)))
        self.approval = dict(state='pending', request_sha256=digest,
            destination='Cursor / '+self.request['account']+' / '+self.request['model'])
        self.write_approval()

    def write_approval(self):
        (self.root/'approval.json').write_text(json.dumps(self.approval))

    def refuses_before_external_command(self, reason):
        with patch.object(runner.sys, 'argv', ['runner',str(self.manifest)]), \
             patch.object(runner.subprocess, 'run') as command, \
             patch.object(runner.subprocess, 'Popen') as launch:
            with self.assertRaisesRegex(SystemExit, reason):
                runner.main()
            command.assert_not_called()
            launch.assert_not_called()
        self.assertFalse((self.root/'run').exists())

    def test_pending_code_does_not_send(self):
        self.refuses_before_external_command('not approved')

    def test_changed_image_does_not_send(self):
        (self.root/'image.png').write_bytes(b'changed')
        self.refuses_before_external_command('image changed')

    def test_changed_destination_does_not_send(self):
        self.approval.update(state='approved',destination='different recipient')
        self.write_approval()
        self.refuses_before_external_command('not approved')


if __name__ == '__main__':
    unittest.main()

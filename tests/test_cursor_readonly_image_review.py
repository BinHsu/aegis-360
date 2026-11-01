"""The supervised Cursor stream must close after its final result and EOF."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
RUNNER = REPO / 'scripts/run_cursor_readonly_image_review.py'


class CursorReadOnlyReviewTest(unittest.TestCase):
    def test_successful_stream_exits_after_eof(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / 'snapshot'
            snapshot.mkdir()
            files = []
            for i in range(36):
                path = snapshot / f'case-{i:02d}.png'
                path.write_bytes(b'fake image ' + str(i).encode())
                path.chmod(0o444)
            prompt = snapshot / 'prompt.txt'
            prompt.write_text('Synthetic review prompt')
            prompt.chmod(0o444)
            for path in sorted(snapshot.iterdir()):
                files.append({'name': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                              'bytes': path.stat().st_size})
            manifest = {'model': 'grok-4.7-high', 'account': 'example-account@example.invalid',
                        'batch': 'one request only; no retries or added files',
                        'workspace': str(snapshot), 'files': files, 'prompt': prompt.read_text()}
            digest = hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
            auth = root / 'send-authorization.json'
            auth.write_text(json.dumps({'manifest': manifest, 'manifest_sha256': digest, 'code': '123'}))
            fake = root / 'cursor-agent'
            fake.write_text('''#!/usr/bin/env python3
import json, sys
from pathlib import Path
if sys.argv[1:] == ['status']:
    print('Logged in as example-account@example.invalid')
    sys.exit(0)
workspace = Path(sys.argv[sys.argv.index('--workspace') + 1])
for path in sorted(workspace.glob('*.png')):
    call = {'readToolCall': {'args': {'path': str(path)}}}
    print(json.dumps({'type': 'tool_call', 'subtype': 'started', 'tool_call': call}), flush=True)
    print(json.dumps({'type': 'tool_call', 'subtype': 'completed', 'tool_call': call}), flush=True)
print(json.dumps({'type': 'result', 'subtype': 'success'}), flush=True)
''')
            fake.chmod(0o755)
            env = os.environ.copy()
            env['AEGIS_CURSOR_ACP_ACCOUNT'] = manifest['account']
            env['PATH'] = str(root) + os.pathsep + env.get('PATH', '')
            result = subprocess.run([sys.executable, str(RUNNER), str(auth), '123'],
                                    cwd=REPO, env=env, capture_output=True, text=True,
                                    timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            status = json.loads((root / 'run-v1/status.json').read_text())
            self.assertEqual(status['state'], 'complete')
            self.assertEqual(status['images_read'], 36)


if __name__ == '__main__':
    unittest.main()

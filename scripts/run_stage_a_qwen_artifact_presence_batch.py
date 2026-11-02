#!/usr/bin/env python3
"""Execute the preregistered four-arm artifact-presence screen serially."""

import json
from pathlib import Path
import subprocess
import sys


REPO = Path(__file__).resolve().parents[1]
OUT = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-artifact-presence-synthetic-v1')
ARMS = (('static', 'absent'), ('palette_step', 'absent'),
        ('scene_step', 'absent'), ('artifact_step', 'present'))


def main() -> int:
    for variant, expected in ARMS:
        result_path = OUT / variant / 'result.json'
        if not result_path.exists():
            print('ARM', variant, flush=True)
            process = subprocess.run([sys.executable,
                str(REPO / 'scripts/run_stage_a_qwen_artifact_presence_synthetic.py'),
                variant], cwd=REPO, capture_output=True, text=True, timeout=150)
            if process.returncode or not result_path.is_file():
                raise SystemExit(f'{variant}: operational failure: {process.returncode}')
        result = json.loads(result_path.read_text())
        if (result['state'] != 'sensitivity_pass' or result['observation'] !=
                {'capture_artifact': expected} or result['unexecuted_invocations']):
            raise SystemExit(f'{variant}: semantic or validation failure')
        print('PASS', variant, result['output_sha256'], flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Run six frozen exposed natural-negative artifact arms serially."""

import json
from pathlib import Path
import subprocess
import sys


REPO = Path(__file__).resolve().parents[1]
OUT = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-artifact-presence-real-negatives-v1')


def main() -> int:
    for number in range(1, 7):
        case = f'case-{number:02d}'
        path = OUT / case / 'result.json'
        if not path.exists():
            print('ARM', case, flush=True)
            process = subprocess.run([sys.executable,
                str(REPO / 'scripts/run_stage_a_qwen_artifact_presence_real_negatives.py'),
                case], cwd=REPO, capture_output=True, text=True, timeout=150)
            if process.returncode or not path.is_file():
                raise SystemExit(f'{case}: operational failure: {process.returncode}')
        result = json.loads(path.read_text())
        if (result['state'] != 'sensitivity_pass' or result['observation'] !=
                {'capture_artifact': 'absent'} or result['unexecuted_invocations']):
            raise SystemExit(f'{case}: semantic or validation failure')
        print('PASS', case, result['output_sha256'], flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

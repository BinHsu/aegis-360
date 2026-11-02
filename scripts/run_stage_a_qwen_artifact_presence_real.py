#!/usr/bin/env python3
"""One-shot exposed real artifact-presence diagnostic with frozen assets."""

import hashlib
import sys

import run_stage_a_qwen_artifact as base


SOURCE = base.ROOT / 'build/stage-a-qwen-artifact-presence-real-input-v1'
EXPECTED_REQUEST = 'f525a4d35267b50a4024ce62cffe1b798dac5dbc931df66af232f3555c260d7e'


def main() -> int:
    if len(sys.argv) != 1:
        raise SystemExit('one fixed diagnostic; no arguments')
    if hashlib.sha256((SOURCE / 'request.json').read_bytes()).hexdigest() != EXPECTED_REQUEST:
        raise SystemExit('real request changed')
    base.STAGE = base.ROOT / 'build/stage-a-qwen-artifact-presence-real-v1'
    base.PROMPT = base.ROOT / 'build/stage-a-qwen-artifact-presence-prompt-v1'
    base.PROMPT_MANIFEST = base.REPO / 'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'
    base.SOURCES = {'artifact_step': 'stage-a-qwen-artifact-presence-real-input-v1'}
    sys.argv[:] = [sys.argv[0], 'artifact_step']
    return base.main()


if __name__ == '__main__':
    raise SystemExit(main())

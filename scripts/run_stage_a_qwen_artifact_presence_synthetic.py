#!/usr/bin/env python3
"""Run one frozen artifact-presence synthetic arm with existing limits."""

import run_stage_a_qwen_artifact as base


base.STAGE = base.ROOT / 'build/stage-a-qwen-artifact-presence-synthetic-v1'
base.PROMPT = base.ROOT / 'build/stage-a-qwen-artifact-presence-prompt-v1'
base.PROMPT_MANIFEST = base.REPO / 'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'


if __name__ == '__main__':
    raise SystemExit(base.main())

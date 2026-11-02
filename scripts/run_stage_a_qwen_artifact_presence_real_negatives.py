#!/usr/bin/env python3
"""One-shot natural-negative arm for the artifact-presence prompt."""

import run_stage_a_qwen_artifact as base


base.STAGE = base.ROOT / 'build/stage-a-qwen-artifact-presence-real-negatives-v1'
base.PROMPT = base.ROOT / 'build/stage-a-qwen-artifact-presence-prompt-v1'
base.PROMPT_MANIFEST = base.REPO / 'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'
base.SOURCES = {f'case-{n:02d}': f'stage-a-qwen-crossview-pilot-input-v1/case-{n:02d}'
                for n in range(1, 7)}


if __name__ == '__main__':
    raise SystemExit(base.main())

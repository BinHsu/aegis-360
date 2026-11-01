#!/usr/bin/env python3
"""One-shot bounded static/palette checks for the frozen two-frame video adapter."""

from __future__ import annotations

from pathlib import Path

import run_stage_a_prompt_v2_sensitivity as runner


ROOT = Path('/Volumes/T7/aegis-360-items')
runner.STAGE = ROOT / 'build/stage-a-pair-video-sensitivity-v1'
runner.PROMPT = ROOT / 'build/stage-a-pair-video-prompt-v1'
runner.ADAPTER = ROOT / 'build/stage-a-center-pair-video-adapter-v1/runtime/stage-a-center-pair-video-adapter'
runner.PROMPT_MANIFEST = runner.REPO / 'docs/experiments/stage-a-pair-video-prompt-v1-manifest.json'
runner.REQUIRE_TRANSITION_CONTRADICTS = True


if __name__ == '__main__':
    raise SystemExit(runner.main())

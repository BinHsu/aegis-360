#!/usr/bin/env python3
"""Expose only the suppressed static adapter error in a separate one-shot run."""

from pathlib import Path
import sys

import run_stage_a_qwen_palette_pair as runner


ROOT = Path('/Volumes/T7/aegis-360-items')
runner.STAGE = ROOT / 'build/stage-a-qwen-pair-diagnostic-results-v1'
runner.BUILD = ROOT / 'build/stage-a-qwen-pair-diagnostic-v1'
runner.BINARY_NAME = 'stage-a-qwen-pair-diagnostic'
runner.SOURCE_FILE = 'StageAQwenPairDiagnosticMain.swift'


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] != 'static':
        raise SystemExit('diagnostic permits static only')
    raise SystemExit(runner.main())

#!/usr/bin/env python3
"""Frozen cache-limited candidate with independent synthetic controls."""
import sys
import run_stage_a_qwen_six_row_control as base

base.STAGE = base.ROOT/'build/stage-a-qwen-six-row-cache-controls-v1'
base.RUNS = base.STAGE/'runs'
base.BUILD = base.ROOT/'build/stage-a-qwen-six-row-cache-adapter-v1'
base.FROZEN = base.REPO/'docs/experiments/stage-a-qwen-six-row-cache-freeze-v1.json'
if __name__ == '__main__':
    sys.exit(base.main())

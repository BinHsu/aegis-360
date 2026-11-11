#!/usr/bin/env python3
"""Run one frozen visual-scene replication invocation without prompt changes."""
import sys
import run_stage_a_qwen_crossview_pilot_one as runner

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('case-01','case-02','case-03','case-04') or sys.argv[2] not in ('first','repeat'):
        raise SystemExit('usage: run_stage_a_visual_scene_replication.py case-01|case-02|case-03|case-04 first|repeat')
    case, serial = sys.argv[1:]
    runner.PROMPT = runner.ROOT/'build/stage-a-qwen-visual-scene-prompt-v1'
    runner.PROMPT_MANIFEST = runner.REPO/'docs/experiments/stage-a-qwen-visual-scene-v1-manifest.json'
    runner.STAGE = runner.ROOT/'build/stage-a-visual-scene-replication-v1/qwen-results'
    runner.SOURCES = {f'case-{i:02d}':f'stage-a-visual-scene-replication-v1/qwen-input/case-{i:02d}' for i in range(1,5)}
    sys.argv[:] = [sys.argv[0],'relation',case,serial]
    return runner.main()

if __name__ == '__main__':
    raise SystemExit(main())

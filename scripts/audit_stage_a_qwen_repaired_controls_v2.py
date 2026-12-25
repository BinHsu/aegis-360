#!/usr/bin/env python3
"""Fresh owner-requested trial; preserve all v1 outputs and limits."""
import json
import audit_stage_a_qwen_repaired_controls as previous
previous.RUNS = previous.RUNS.parents[1] / 'stage-a-qwen-repaired-controls-v2/runs'
previous.FREEZE = previous.REPO / 'docs/experiments/stage-a-qwen-repaired-controls-freeze-v2.json'
if __name__ == '__main__':
    print(json.dumps(previous.audit(), sort_keys=True))

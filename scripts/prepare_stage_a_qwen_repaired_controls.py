#!/usr/bin/env python3
"""Freeze the repaired 8B prerequisite diagnostic without changing its labels."""
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    base = Path('/Volumes/T7/aegis-360-items/build')
    target = REPO / 'docs/experiments/stage-a-qwen-repaired-controls-freeze-v1.json'
    if target.exists():
        raise SystemExit('freeze exists; do not overwrite')
    prior = REPO / 'docs/experiments/stage-a-qwen8b-controls-freeze-v1.json'
    frozen = json.loads(prior.read_text())
    for name, expected in frozen['source_sha256'].items():
        if sha(REPO / name) != expected:
            raise ValueError('retained source changed: ' + name)
    frozen['parent_freeze_sha256'] = sha(prior)
    frozen['purpose'] = 'Existing 8B with closed grammar and Qwen image coefficient repair; exposed prerequisite diagnostic, not original Stage A'
    frozen['pixel_audit_sha256'] = sha(base / 'stage-a-pixel-parity-v2/audit.json')
    frozen['runtime_manifest'] = _observe_asset_manifest_shape(
        root=base / 'stage-a-qwen-repaired-adapter-v1/runtime', asset_kind='runtime',
        entrypoint='stage-a-qwen-repaired-adapter-v1')
    frozen['call_sequence'] = [['static', 'first'], ['scene', 'first'],
                               ['static', 'repeat'], ['scene', 'repeat']]
    frozen['runs_per_case'] = 2
    for name in ('scripts/build_stage_a_qwen_repaired_adapter.py',
                 'scripts/run_stage_a_qwen_repaired_control.py',
                 'scripts/audit_stage_a_qwen_repaired_controls.py',
                 'scripts/prepare_stage_a_qwen_repaired_controls.py',
                 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift',
                 'tools/stage_a_vlm/StageAObservationGrammar.swift'):
        frozen['source_sha256'][name] = sha(REPO / name)
    target.write_text(json.dumps(frozen, indent=2, sort_keys=True)+'\n')
    print('Repaired control freeze:', sha(target))


if __name__ == '__main__':
    main()

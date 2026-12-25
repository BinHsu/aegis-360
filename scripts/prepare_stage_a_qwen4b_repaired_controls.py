#!/usr/bin/env python3
"""Freeze one terminal corrected-existing-4B trial; no new model acquisition."""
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
    target = REPO / 'docs/experiments/stage-a-qwen4b-repaired-controls-freeze-v1.json'
    if target.exists() or (base / 'stage-a-qwen4b-repaired-controls-v1').exists():
        raise SystemExit('existing freeze/run; inspect instead of retry')
    parent = REPO / 'docs/experiments/stage-a-qwen-occlusion-freeze-v1.json'
    frozen = json.loads(parent.read_text())
    for name, expected in frozen['source_sha256'].items():
        if sha(REPO / name) != expected:
            raise ValueError('retained source changed: ' + name)
    parity = base / 'stage-a-pixel-parity-v2/audit.json'
    if json.loads(parity.read_text())['state'] != 'pass':
        raise ValueError('pixel prerequisite failed')
    frozen.update(parent_freeze_sha256=sha(parent), pixel_audit_sha256=sha(parity),
        purpose='One existing4B corrected-pixel/compiled-grammar prerequisite trial',
        repeat_definition='Exact stdout bytes AND expected class AND every expected field',
        terminal_rule='No further model/configuration trial without a separately justified owner decision',
        outcomes={'all_four_pass': 'Only separately frozen further prerequisites/smoke/original acceptance may follow',
                  'any_reject': 'Preserve and stop; no tuning or retry',
                  'resource_stop': 'Record operational infeasibility, not semantic failure; stop'},
        runtime_manifest=_observe_asset_manifest_shape(
            root=base / 'stage-a-qwen-repaired-adapter-v1/runtime', asset_kind='runtime',
            entrypoint='stage-a-qwen-repaired-adapter-v1'))
    for name in ('scripts/run_stage_a_qwen4b_repaired_control.py',
                 'scripts/audit_stage_a_qwen4b_repaired_controls.py',
                 'scripts/prepare_stage_a_qwen4b_repaired_controls.py',
                 'scripts/build_stage_a_qwen_repaired_adapter.py',
                 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift',
                 'tools/stage_a_vlm/StageAObservationGrammar.swift'):
        frozen['source_sha256'][name] = sha(REPO / name)
    target.write_text(json.dumps(frozen, indent=2, sort_keys=True)+'\n')
    print('Frozen one corrected4B trial:', sha(target))


if __name__ == '__main__':
    main()

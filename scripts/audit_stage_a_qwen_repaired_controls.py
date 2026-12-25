#!/usr/bin/env python3
"""Read-only audit of the frozen bounded-cache control schedule."""
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'src'))
from aegis360.sparse_story_semantics import _strict_raw, derive_event_class
from aegis360.stage_a_six_row_receipt import validate_receipt
from aegis360.stage_a_row_role_receipt import validate_role_receipt, validate_fields

ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-occlusion-controls-v1')
RUNS = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-repaired-controls-v1/runs')
FREEZE = REPO/'docs/experiments/stage-a-qwen-repaired-controls-freeze-v1.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit():
    frozen_raw = FREEZE.read_bytes(); frozen = json.loads(frozen_raw)
    controls_raw = (ROOT/'manifest.json').read_bytes()
    require(sha(controls_raw)==frozen['controls_manifest_sha256'], 'control manifest hash')
    for name, expected in frozen['source_sha256'].items():
        require(sha((REPO/name).read_bytes())==expected,'source hash: '+name)
    require(sha((ROOT/'blind-review.json').read_bytes())==frozen['blind_review_sha256'],'blind review identity')
    require(json.loads((ROOT/'blind-review.json').read_text())['state']=='pass','blind review prerequisite')
    load=RUNS.parents[1]/'stage-a-qwen8b-load-v1/runs/static/first/result.json'
    require(sha(load.read_bytes())==frozen['load_result_sha256'],'load lineage')
    controls = json.loads(controls_raw)['cases']
    require([r['case'] for r in controls]==frozen['sequence'], 'control order')
    for probe in ('probe','probe-read','probe-model','probe-network','probe-write'):
        r=json.loads((RUNS/'static'/probe/'result.json').read_text())
        require(r['state']=='probe_pass' and r['invocations']==1 and r['completed']
                and r['group_gone'] and r['postcheck_passed']
                and r['freeze_sha256']==sha(frozen_raw),'native probe: '+probe)
    rows=[]; first={}; gap=False; failed=False
    for case_name, serial in frozen['call_sequence']:
        case=next(x for x in controls if x['case']==case_name)
        out=RUNS/case['case']/serial
        path=out/'result.json'
        if not path.exists():
            gap=True;continue
        r=json.loads(path.read_text())
        if r['state']=='running':
            gap=True;continue
        require(not gap and not failed, 'execution after missing or failed prerequisite')
        require(r['freeze_sha256']==sha(frozen_raw),'run freeze identity')
        raw=(out/'stdout.bin').read_bytes()
        require(sha(raw)==r['stdout_sha256'],'stdout hash')
        require(sha((out/'request.json').read_bytes())==r['request_sha256'],'request hash')
        if r['state']=='invalid':
            failed=True;rows.append({'case':case['case'],'serial':serial,'state':'invalid'});continue
        receipt=json.loads((out/'scratch/input-receipt.json').read_text())
        validate_receipt(receipt,case['image_sha256s'])
        validate_role_receipt(json.loads((out/'scratch/row-role-receipt.json').read_text()), receipt, (REPO/'prompts/sparse-story-stage-a-v1/prompt.txt').read_text())
        require(r['invocations']==1 and r['completed'] and r['group_gone']
                and r['postcheck_passed'] and r['monitor_stop_reason'] is None,'native completion')
        require(r['peak_sampled_rss_bytes'] > 0, 'RSS observation missing')
        metrics=json.loads((out/'scratch/stage-a-guided-metrics.json').read_text())
        require(metrics==r['mlx_metrics'],'MLX metrics')
        samples=[json.loads(line) for line in (out/'scratch/memory-progress.jsonl').read_text().splitlines()]
        require(samples and samples[0]['stage']=='before_load'
                and any(x['stage']=='after_generate' for x in samples),'memory trace completeness')
        require(all(x['cache_limit_bytes']==frozen['cache_limit_bytes'] for x in samples),'cache setting')
        observed=derive_event_class(_strict_raw(raw))
        equal=serial=='first' or first[case['case']]==raw
        if serial=='first':first[case['case']]=raw
        passed=observed==case['expected'] and equal and validate_fields(_strict_raw(raw),case['expected_fields'])
        require(r['state']==('pass' if passed else 'reject'),'result classification')
        failed=not passed
        rows.append({'case':case['case'],'serial':serial,'state':r['state'],
            'observed':observed,'repeat_equal':equal if serial=='repeat' else None,
            'controller_seconds':r['elapsed_seconds'],
            'mlx_peak_active_bytes':metrics['peak_active_bytes'],
            'host_swap_rise_bytes':r['peak_swap_bytes']-r['baseline_swap_bytes']})
    return {'audit':'pass','candidate':'reject' if failed else 'pass' if len(rows)==len(frozen['call_sequence']) else 'incomplete',
            'completed_or_stopped':len(rows),'uncompleted':len(frozen['call_sequence'])-len(rows),'rows':rows}

if __name__=='__main__':
    print(json.dumps(audit(),sort_keys=True))

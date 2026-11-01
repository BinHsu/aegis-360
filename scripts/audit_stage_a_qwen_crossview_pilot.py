#!/usr/bin/env python3
"""Audit first serial Qwen pilot outputs and bind against provisional labels."""
import hashlib
import json
from pathlib import Path
import sys

REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from aegis360.stage_a_qwen_narrow_binder import bind_narrow_center
ROOT=Path('/Volumes/T7/aegis-360-items/build')
INPUT=ROOT/'stage-a-qwen-crossview-pilot-input-v1'
OUTPUT=ROOT/'stage-a-qwen-crossview-pilot-results-v1/first'
REVIEW=ROOT/'stage-a-crossview-holdout-v1/local-assessment.json'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    target=OUTPUT/'aggregate.json'
    if target.exists(): raise SystemExit('aggregate already exists')
    labels={row['case_id']:row['class'] for row in json.loads(REVIEW.read_text())['cases']}
    if set(labels)!={f'case-{n:02d}' for n in range(1,7)}:
        raise SystemExit('provisional case set changed')
    rows=[]
    for n in range(1,7):
        case=f'case-{n:02d}';proof=json.loads((INPUT/case/'result.json').read_text())
        if proof['state']!='pass': raise SystemExit('input proof failed')
        raw={}
        detail={}
        for question,field in (('relation','center_relation'),('artifact','capture_artifact')):
            path=OUTPUT/case/question
            result=json.loads((path/'result.json').read_text())
            data=(path/'stdout.bin').read_bytes()
            if result['state']!='observed' or result['variant']!=case or result['question']!=question or result['serial']!='first':
                raise SystemExit('invocation state mismatch')
            if result['input_sha256s']!=proof['image_sha256s'] or sha(path/'stdout.bin')!=result['output_sha256']:
                raise SystemExit('input or output hash mismatch')
            if result['exit_code']!=0 or result['stop_reason'] is not None or result['unexecuted_invocations']!=0 or (path/'stderr.bin').stat().st_size:
                raise SystemExit('operational failure')
            metrics=json.loads((path/'stage-a-guided-metrics.json').read_text())
            trace=json.loads((path/'choice-trace.json').read_text())
            if not all(type(metrics.get(k)) is int and metrics[k]>=0 for k in ('peak_active_bytes','final_active_bytes','final_cache_bytes')) or not isinstance(trace.get('choices'),list):
                raise SystemExit('metrics or trace invalid')
            if result['observation']!=json.loads(data) or set(result['observation'])!={field}:
                raise SystemExit('observation mismatch')
            raw[question]=data
            detail[question]={'value':result['observation'][field], 'output_sha256':sha(path/'stdout.bin'),
                              'elapsed_seconds':result['elapsed_seconds'],
                              'peak_sampled_rss_bytes':result['peak_sampled_rss_bytes'],
                              'swap_rise_bytes':result['swap_rise_bytes']}
        observed=bind_narrow_center(raw['relation'],raw['artifact'])
        rows.append({'case_id':case,'observed_class':observed,'provisional_class':labels[case],
                     'match':observed==labels[case],'questions':detail})
    matches=sum(row['match'] for row in rows)
    state='provisional_match' if matches==6 else 'rejected_provisional_mismatch'
    aggregate={'state':state,'case_count':6,'request_count':12,'matches':matches,
               'mismatches':6-matches,'rows':rows,'label_authority':'local/Grok sampled-frame provisional only',
               'artifact_positive_real_cases':0,'repeat_authorized_by_protocol':matches==6}
    target.write_text(json.dumps(aggregate,sort_keys=True,indent=2))
    print(json.dumps({'state':state,'matches':matches,'mismatches':6-matches,
                      'mismatch_cases':[r['case_id'] for r in rows if not r['match']],
                      'aggregate_sha256':sha(target)},sort_keys=True))
if __name__=='__main__': main()

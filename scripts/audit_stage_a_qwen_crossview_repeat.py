#!/usr/bin/env python3
"""Verify all repeated local Qwen outputs and compare exact bytes to first run."""
import hashlib
import json
from pathlib import Path
import sys
REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from aegis360.stage_a_qwen_narrow_binder import bind_narrow_center
BASE=Path('/Volumes/T7/aegis-360-items/build')
ROOT=BASE/'stage-a-qwen-crossview-pilot-results-v1'
INPUT=BASE/'stage-a-qwen-crossview-pilot-input-v1'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    prior=json.loads((ROOT/'first/aggregate.json').read_text())
    if prior['state']!='provisional_match' or len(prior['rows'])!=6:raise SystemExit('first audit not passed')
    target=ROOT/'repeat/aggregate.json'
    if target.exists():raise SystemExit('repeat audit exists')
    rows=[]
    for n in range(1,7):
        case=f'case-{n:02d}';proof=json.loads((INPUT/case/'result.json').read_text())
        if proof['state']!='pass':raise SystemExit('input proof changed')
        raw={};details=[]
        for question,field in (('relation','center_relation'),('artifact','capture_artifact')):
            first=ROOT/'first'/case/question
            second=ROOT/'repeat'/case/question
            result=json.loads((second/'result.json').read_text())
            if result['state']!='observed' or result['variant']!=case or result['question']!=question or result['serial']!='repeat':raise SystemExit('repeat state mismatch')
            if result['input_sha256s']!=proof['image_sha256s'] or result['exit_code']!=0 or result['stop_reason'] is not None or result['unexecuted_invocations']!=0:raise SystemExit('repeat operational failure')
            if (second/'stderr.bin').stat().st_size:raise SystemExit('repeat stderr')
            metrics=json.loads((second/'stage-a-guided-metrics.json').read_text())
            trace=json.loads((second/'choice-trace.json').read_text())
            if not all(type(metrics.get(k)) is int and metrics[k]>=0 for k in ('peak_active_bytes','final_active_bytes','final_cache_bytes')) or not isinstance(trace.get('choices'),list):raise SystemExit('repeat metrics/trace invalid')
            data=(second/'stdout.bin').read_bytes()
            if sha(second/'stdout.bin')!=result['output_sha256'] or data!=(first/'stdout.bin').read_bytes():raise SystemExit('repeat bytes differ')
            if result['observation']!=json.loads(data) or set(result['observation'])!={field}:raise SystemExit('repeat observation invalid')
            raw[question]=data;details.append({'question':question,'output_sha256':sha(second/'stdout.bin'),'choice_count':len(trace['choices'])})
        label=bind_narrow_center(raw['relation'],raw['artifact'])
        expected=prior['rows'][n-1]
        if expected['case_id']!=case or label!=expected['observed_class']:raise SystemExit('repeat class changed')
        rows.append({'case_id':case,'class':label,'questions':details})
    aggregate={'state':'byte_identical_repeat','case_count':6,'request_count':12,'identical_output_count':12,'rows':rows}
    target.write_text(json.dumps(aggregate,sort_keys=True,indent=2))
    print(json.dumps({'state':aggregate['state'],'identical_output_count':12,'aggregate_sha256':sha(target)},sort_keys=True))
if __name__=='__main__':main()

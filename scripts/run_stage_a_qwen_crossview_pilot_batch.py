#!/usr/bin/env python3
"""Run the predeclared 12-request serial local pilot; never retry a case."""
import json
from pathlib import Path
import subprocess
import sys

REPO=Path(__file__).resolve().parents[1]
ROOT=Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-crossview-pilot-results-v1')

def main():
    if len(sys.argv)!=2 or sys.argv[1] not in ('first','repeat'):
        raise SystemExit('usage: run_stage_a_qwen_narrow_pilot_batch.py first|repeat')
    serial=sys.argv[1]
    if serial=='repeat':
        prior=ROOT/'first/aggregate.json'
        if not prior.is_file() or json.loads(prior.read_text())['state']!='provisional_match':
            raise SystemExit('first series did not pass provisional gate')
    for n in range(1,7):
        case=f'case-{n:02d}'
        for question in ('relation','artifact'):
            cmd=[sys.executable,str(REPO/'scripts/run_stage_a_qwen_crossview_pilot_one.py'),question,case,serial]
            result=subprocess.run(cmd,cwd=REPO,text=True,capture_output=True,timeout=150)
            if result.stdout:
                try:
                    row=json.loads(result.stdout)
                    print(json.dumps({'case':case,'question':question,'state':row['state'],
                                      'observation':row['observation'],'elapsed_seconds':row['elapsed_seconds']},sort_keys=True),flush=True)
                except (ValueError,KeyError):
                    print(json.dumps({'case':case,'question':question,'state':'unparseable_runner_output'},sort_keys=True),flush=True)
            if result.returncode:
                raise SystemExit(f'pilot stopped at {case} {question}; inspect its one-shot output')
    print(json.dumps({'serial':serial,'state':'invocations_complete','count':12},sort_keys=True),flush=True)
if __name__=='__main__':main()

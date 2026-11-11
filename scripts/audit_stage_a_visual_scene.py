#!/usr/bin/env python3
"""Read-only audit of the frozen visual-setting development screen."""
import hashlib
import json
from pathlib import Path
import run_stage_a_qwen_crossview_relation as synthetic

ROOT = Path('/Volumes/T7/aegis-360-items/build')
PROMPT_HASH = 'eb2b37b7e439cca293e778d1090d64033e920fd159cfd467478a1d04dbda8738'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def audit():
    cases = [(ROOT/'stage-a-qwen-visual-scene-synthetic-v1'/name,
              ROOT/source, 'changed' if name == 'scene_step' else 'same')
             for name, source in synthetic.SOURCES.items()]
    for serial, numbers in [('first', range(1, 6)), ('repeat', [3])]:
        for number in numbers:
            case = f'case-{number:02d}'
            cases.append((ROOT/'stage-a-qwen-visual-scene-real-v1'/serial/case/'relation',
                          ROOT/'stage-a-two-source-nov09/qwen-input'/case,
                          'changed' if number == 3 else 'same'))
    require(len(cases) == 10, 'frozen case count')
    rows = []
    for run, source, expected in cases:
        result = json.loads((run/'result.json').read_text())
        request = json.loads((run/'request.json').read_text())
        raw = (run/'stdout.bin').read_bytes()
        require(result['exit_code'] == 0 and result['stop_reason'] is None
                and result['validation_error'] is None
                and result['unexecuted_invocations'] == 0, 'operational: '+str(run))
        require(not (run/'stderr.bin').read_bytes(), 'stderr')
        require(sha(run/'stdout.bin') == result['output_sha256']
                and sha(run/'request.json') == result['request_sha256'], 'output/request hash')
        require(result['prompt_manifest_sha256'] == PROMPT_HASH
                == request['prompt_schema']['manifest_sha256'], 'prompt hash')
        images = [sha(source/'bundle'/x['path']) for x in request['media']]
        require(images == result['input_sha256s'] and len(images) == 6, 'input binding')
        require(json.loads(raw) == result['observation'] == {'center_relation': expected}, 'label/schema')
        for name in ['choice-trace.json', 'stage-a-guided-metrics.json']:
            json.loads((run/name).read_text())
        rows.append({'run': str(run.relative_to(ROOT)), 'relation': expected,
                     'swap_rise_bytes': result['swap_rise_bytes']})
    real = ROOT/'stage-a-qwen-visual-scene-real-v1'
    require((real/'first/case-03/relation/stdout.bin').read_bytes()
            == (real/'repeat/case-03/relation/stdout.bin').read_bytes(), 'repeat differs')
    return {'audit': 'pass', 'invocations': 10, 'unexecuted': 0, 'rows': rows,
            'resource_acceptance': 'not established; system swap rise requires controlled follow-up'}

if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True))

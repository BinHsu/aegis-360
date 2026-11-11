#!/usr/bin/env python3
"""Audit exact review lineage, native bindings and eight retained observations."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-visual-scene-replication-v1')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def audit(root=ROOT):
    review = root/'review'
    require(sha(review/'batch.json') == 'd8e26813eecf1c5388fa32bfd851931967194b0414077bac6cc18c3bfdca0c85', 'batch hash')
    require(sha(review/'local-labels.json') == '01eb1deb22cadc56a7eface4bf4e00c7bc83464f520fd8f4374518cac79e6954', 'label hash')
    require(sha(root/'qwen-input/manifest.json') == '97060cec11007fe7bdfdd7715a64e0933309bad8440feb572ff7c0ed5651e373', 'input manifest')
    batch = json.loads((review/'batch.json').read_text())
    rows = []; correct = 0; swaps = []; elapsed = []; rss = []
    for n, expected in enumerate(('changed','same','changed','same'),1):
        spec = batch['requests'][n-1]
        g = json.loads((review/f'result-{n}.json').read_text())
        require(g['state'] == 'complete' and g['stop_reason'] == 'end_turn' and not g['tool_seen'], 'review operational')
        require(g['request_sha256'] == spec['request_sha256'], 'review binding')
        require(json.loads(g['response_text'])['center_relation'] == expected, 'review disagreement')
        for im in spec['request']['images']:
            require(sha(Path(im['path'])) == im['sha256'], 'review pixels')
        case = f'case-{n:02d}'; source = root/'qwen-input'/case
        proof = json.loads((source/'result.json').read_text())
        require(proof['grok_sha256'] == sha(review/f'result-{n}.json'), 'review lineage')
        raws = []; values = []
        for serial in ('first','repeat'):
            run = root/'qwen-results'/serial/case/'relation'
            result = json.loads((run/'result.json').read_text())
            req = json.loads((run/'request.json').read_text()); raw = (run/'stdout.bin').read_bytes()
            require(result['state'] == 'observed' and result['exit_code'] == 0 and result['stop_reason'] is None and result['validation_error'] is None and result['unexecuted_invocations'] == 0, 'native operational')
            require(not (run/'stderr.bin').read_bytes(), 'stderr')
            require(result['output_sha256'] == sha(run/'stdout.bin') and result['request_sha256'] == sha(run/'request.json'), 'run hashes')
            require(result['prompt_manifest_sha256'] == req['prompt_schema']['manifest_sha256'] == 'eb2b37b7e439cca293e778d1090d64033e920fd159cfd467478a1d04dbda8738', 'prompt changed')
            require(result['model_manifest_sha256'] == '5fc8dd19cb669e115d112c303797cf11e6f4fded07af987d08c4e8772cd0fefb', 'model changed')
            require([sha(source/'bundle'/x['path']) for x in req['media']] == result['input_sha256s'] == proof['image_sha256s'], 'native images')
            value = json.loads(raw)
            require(set(value) == {'center_relation'} and value == result['observation'] and value['center_relation'] in ('same','changed','unclear'), 'schema')
            metrics = json.loads((run/'stage-a-guided-metrics.json').read_text())
            trace = json.loads((run/'choice-trace.json').read_text())
            require(isinstance(trace['choices'],list) and all(type(metrics[k]) is int and metrics[k]>=0 for k in ('peak_active_bytes','final_active_bytes','final_cache_bytes')), 'metrics/trace')
            raws.append(raw);values.append(value['center_relation']);correct += value['center_relation'] == expected
            swaps.append(result['swap_rise_bytes']);elapsed.append(result['elapsed_seconds']);rss.append(result['peak_sampled_rss_bytes'])
        rows.append(dict(case=case,expected=expected,observed=values,identical=raws[0]==raws[1]))
    return dict(audit='pass',invocations=8,unexecuted=0,correct=correct,rows=rows,max_swap_rise_bytes=max(swaps),elapsed_range=[min(elapsed),max(elapsed)],max_sampled_rss_bytes=max(rss))

if __name__ == '__main__':
    print(json.dumps(audit(),sort_keys=True))

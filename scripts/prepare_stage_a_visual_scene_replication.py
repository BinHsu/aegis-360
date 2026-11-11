#!/usr/bin/env python3
"""Bind independently reviewed visual-scene packets; refuse disagreement/reuse."""
import copy
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
REVIEW = REPO/'.task-ledger/visual-scene-replication-review-v1'
ROOT = Path('/Volumes/T7/aegis-360-items/build')
STAGE = ROOT/'stage-a-visual-scene-replication-v1'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert sha(REVIEW/'batch.json') == 'd8e26813eecf1c5388fa32bfd851931967194b0414077bac6cc18c3bfdca0c85'
    assert sha(REVIEW/'local-labels.json') == '01eb1deb22cadc56a7eface4bf4e00c7bc83464f520fd8f4374518cac79e6954'
    batch = json.loads((REVIEW/'batch.json').read_text())
    labels = json.loads((REVIEW/'local-labels.json').read_text())['cases']
    images = {x['name']: x for x in json.loads((STAGE/'images.json').read_text())}
    reviews = []
    for item in labels:
        n = item['case']
        spec = json.loads((REVIEW/f'manifest-{n}.json').read_text())
        assert spec == batch['requests'][n-1]
        result = json.loads((REVIEW/f'run-{n}/result.json').read_text())
        assert result['state'] == 'complete' and not result['tool_seen'] and result['stop_reason'] == 'end_turn'
        assert result['request_sha256'] == spec['request_sha256']
        answer = json.loads(result['response_text'])
        assert answer['center_relation'] == item['relation'], 'Independent label disagreement'
        for im in spec['request']['images']:
            assert sha(Path(im['path'])) == im['sha256']
        reviews.append(result)
    for name, item in images.items():
        p = STAGE/name
        assert sha(p) == item['sha256'] and p.stat().st_size == item['bytes']
    out = STAGE/'qwen-input'
    out.mkdir(exist_ok=False)
    retained = STAGE/'review'
    retained.mkdir(exist_ok=False)
    for name in ('batch.json','local-labels.json','authorization.json'):
        shutil.copyfile(REVIEW/name, retained/name)
    for n in range(1,5):
        shutil.copyfile(REVIEW/f'manifest-{n}.json', retained/f'manifest-{n}.json')
        shutil.copyfile(REVIEW/f'run-{n}/result.json', retained/f'result-{n}.json')
    template = json.loads((ROOT/'stage-a-qwen-narrow-pilot-input-v1/case-03/request.json').read_text())
    manifest = []
    for item in labels:
        n = item['case']; case = f'case-{n:02d}'
        packet = 'packet-'+f'{11110000000000000000+n:020d}'
        dest = out/case; bundle = dest/'bundle/media'/packet; bundle.mkdir(parents=True)
        hashes = []
        for i, label in enumerate(('early_far','early_near','before','after','late_near','late_far'),1):
            source = STAGE/f'{case}-{label}.png'; p = bundle/f'row-{i:02d}.png'
            shutil.copyfile(source,p)
            with Image.open(p) as im:
                assert im.size == (960,540) and im.mode == 'RGB'
            assert sha(p) == images[source.name]['sha256']
            hashes.append(sha(p)); p.chmod(0o444)
        req = copy.deepcopy(template); req['packet_id'] = packet; req['projection']['packet_id'] = packet
        for i,row in enumerate(req['projection']['rows'],1):
            row['media_ref'] = f'media/{packet}/row-{i:02d}.png'
        for i,row in enumerate(req['media'],1):
            row['media_ref'] = f'media/{packet}/row-{i:02d}.png'; row['path'] = row['media_ref']
        (dest/'request.json').write_text(json.dumps(req,sort_keys=True,separators=(',',':')))
        (dest/'result.json').write_text(json.dumps(dict(state='pass',image_sha256s=hashes,grok_sha256=sha(REVIEW/f'run-{n}/result.json')),sort_keys=True))
        manifest.append(dict(case=case,request_sha256=sha(dest/'request.json'),result_sha256=sha(dest/'result.json')))
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('input_manifest_sha256',sha(out/'manifest.json'))

if __name__ == '__main__':
    main()

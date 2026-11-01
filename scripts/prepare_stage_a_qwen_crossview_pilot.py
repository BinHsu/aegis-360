#!/usr/bin/env python3
"""Freeze six existing blinded center pairs as 960x540 model inputs on T7."""
from pathlib import Path
import hashlib
import json
import sys
from PIL import Image

REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from aegis360.sparse_story_runner_contract import canonical_adapter_request_shape_bytes,validate_adapter_request_shape
ROOT=Path('/Volumes/T7/aegis-360-items')
REVIEW=ROOT/'build/stage-a-crossview-holdout-v1'
SOURCE=REVIEW/'snapshot'
DEST=ROOT/'build/stage-a-qwen-crossview-pilot-input-v1'
TEMPLATE=ROOT/'build/stage-a-guided-sensitivity-static-v1/request.json'

def sha(path):
    d=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(4*1024*1024),b''): d.update(block)
    return d.hexdigest()

def main():
    if DEST.exists(): raise SystemExit('pilot input root exists')
    manifest=json.loads((REVIEW/'snapshot-manifest.json').read_text())
    records={row['name']:row for row in manifest['files']}
    names={f'case-{i:02d}-{side}.png' for i in range(1,7) for side in ('before','after')}
    if not names <= records.keys(): raise SystemExit('review manifest missing center frames')
    template=json.loads(TEMPLATE.read_text())
    old=template['packet_id']
    for number in range(1,7):
        case=f'case-{number:02d}';stage=DEST/case;bundle=stage/'bundle'
        req=json.loads(json.dumps(template));new='packet-'+str(number)*20
        req['packet_id']=new;req['projection']['packet_id']=new
        for row,media in zip(req['projection']['rows'],req['media'],strict=True):
            row['media_ref']=row['media_ref'].replace(old,new)
            media['media_ref']=media['media_ref'].replace(old,new)
            media['path']=media['path'].replace(old,new)
        validate_adapter_request_shape(req)
        bundle.mkdir(parents=True)
        (stage/'request.json').write_bytes(canonical_adapter_request_shape_bytes(req))
        outputs=[]
        for index,media in enumerate(req['media']):
            side='before' if index<3 else 'after'
            name=f'{case}-{side}.png';source=SOURCE/name
            if sha(source)!=records[name]['sha256'] or source.stat().st_size!=records[name]['bytes']:
                raise SystemExit('review source changed')
            with Image.open(source) as image:
                if image.size!=(640,360) or image.format!='PNG': raise SystemExit('review image shape changed')
                resized=image.convert('RGB').resize((960,540),Image.Resampling.LANCZOS)
            dest=bundle/media['path'];dest.parent.mkdir(parents=True,exist_ok=True)
            resized.save(dest,format='PNG');dest.chmod(0o444)
            outputs.append({'source_name':name,'source_sha256':records[name]['sha256'],
                            'path':media['path'],'copy_sha256':sha(dest)})
        assert len({r['copy_sha256'] for r in outputs[:3]})==1
        assert len({r['copy_sha256'] for r in outputs[3:]})==1
        (stage/'input-manifest.json').write_text(json.dumps({'case_id':case,'resampling':'Pillow-12.2.0-Lanczos-640x360-to-960x540','rows':outputs},sort_keys=True,indent=2))
    print(json.dumps({'state':'prepared','cases':6,'source_manifest_sha256':sha(REVIEW/'snapshot-manifest.json')},sort_keys=True))
if __name__=='__main__': main()

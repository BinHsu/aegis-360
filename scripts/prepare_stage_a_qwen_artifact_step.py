#!/usr/bin/env python3
"""Create a bounded synthetic missing-image-stripe pair on T7."""
import hashlib
import json
from pathlib import Path
import sys
from PIL import ImageDraw
from prepare_stage_a_qwen_scene_step import scene

REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from aegis360.sparse_story_runner_contract import canonical_adapter_request_shape_bytes,validate_adapter_request_shape
ROOT=Path('/Volumes/T7/aegis-360-items')
SOURCE=ROOT/'build/stage-a-qwen-scene-step-v1'
DEST=ROOT/'build/stage-a-qwen-artifact-step-v1'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    if DEST.exists(): raise SystemExit('artifact-step stage exists')
    prior=json.loads((SOURCE/'result.json').read_text())
    if prior['state']!='pass': raise SystemExit('source fixture unverified')
    req=json.loads((SOURCE/'request.json').read_text())
    old=req['packet_id'];new='packet-'+'f'*20
    req['packet_id']=new;req['projection']['packet_id']=new
    for row,media in zip(req['projection']['rows'],req['media'],strict=True):
        row['media_ref']=row['media_ref'].replace(old,new)
        media['media_ref']=media['media_ref'].replace(old,new)
        media['path']=media['path'].replace(old,new)
    validate_adapter_request_shape(req)
    (DEST/'bundle').mkdir(parents=True)
    (DEST/'request.json').write_bytes(canonical_adapter_request_shape_bytes(req))
    clean=scene('room');broken=scene('room');d=ImageDraw.Draw(broken)
    for i in range(4):
        x=(i%2)*480;y=(i//2)*270
        d.rectangle((x+225,y,x+310,y+269),fill=(0,0,0))
        for k in range(10):
            yy=y+10+k*25
            d.polygon([(x+205,yy),(x+225,yy+7),(x+225,yy+15)],fill=(255,255,255))
            d.polygon([(x+310,yy+5),(x+330,yy+12),(x+310,yy+19)],fill=(255,255,255))
    hashes=[]
    for i,media in enumerate(req['media']):
        path=DEST/'bundle'/media['path'];path.parent.mkdir(parents=True,exist_ok=True)
        (clean if i<3 else broken).save(path,format='PNG');path.chmod(0o444);hashes.append(sha(path))
    assert len(set(hashes[:3]))==len(set(hashes[3:]))==1 and hashes[0]!=hashes[3]
    (DEST/'result.json').write_text(json.dumps({'state':'pass','image_sha256s':hashes,'scope':'synthetic_image_damage_input_only'},sort_keys=True,indent=2))
    print(json.dumps({'state':'pass','before_sha256':hashes[0],'after_sha256':hashes[3]},sort_keys=True))
if __name__=='__main__': main()

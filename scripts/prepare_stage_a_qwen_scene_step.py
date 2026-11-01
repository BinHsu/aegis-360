#!/usr/bin/env python3
"""Create a bounded synthetic indoor-to-mountain center change on T7."""
import hashlib
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_runner_contract import canonical_adapter_request_shape_bytes, validate_adapter_request_shape

ROOT = Path('/Volumes/T7/aegis-360-items')
SOURCE = ROOT / 'build/stage-a-guided-sensitivity-static-v1'
DEST = ROOT / 'build/stage-a-qwen-scene-step-v1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def scene(kind):
    image = Image.new('RGB',(960,540))
    d=ImageDraw.Draw(image)
    for i in range(4):
        x=(i%2)*480; y=(i//2)*270
        if kind=='room':
            d.rectangle((x,y,x+479,y+269),fill=(220,204,178))
            d.rectangle((x,y+185,x+479,y+269),fill=(123,93,70))
            d.rectangle((x+30,y+25,x+150,y+145),fill=(115,165,194),outline=(95,75,65),width=10)
            d.rectangle((x+170,y+145,x+410,y+225),fill=(142,58,57),outline=(73,43,44),width=6)
            d.rectangle((x+190,y+115,x+240,y+150),fill=(142,58,57))
            d.rectangle((x+340,y+115,x+390,y+150),fill=(142,58,57))
            d.ellipse((x+50,y+195,x+165,y+250),fill=(185,150,105))
        else:
            d.rectangle((x,y,x+479,y+269),fill=(105,171,221))
            d.ellipse((x+350,y+25,x+420,y+95),fill=(255,224,102))
            d.polygon([(x,y+210),(x+145,y+45),(x+280,y+215)],fill=(98,106,119))
            d.polygon([(x+165,y+215),(x+360,y+60),(x+479,y+210)],fill=(73,91,109))
            d.polygon([(x+115,y+80),(x+145,y+45),(x+175,y+80)],fill=(239,242,244))
            d.polygon([(x+330,y+85),(x+360,y+60),(x+390,y+85)],fill=(239,242,244))
            d.rectangle((x,y+210,x+479,y+269),fill=(67,132,69))
            d.polygon([(x+180,y+269),(x+245,y+210),(x+290,y+269)],fill=(169,144,107))
    return image

def main():
    if DEST.exists(): raise SystemExit('scene-step stage exists')
    prior=json.loads((SOURCE/'result.json').read_text())
    if prior['state']!='pass': raise SystemExit('source fixture unverified')
    req=json.loads((SOURCE/'request.json').read_text())
    old=req['packet_id']; new='packet-'+'e'*20
    req['packet_id']=new; req['projection']['packet_id']=new
    for row,media in zip(req['projection']['rows'],req['media'],strict=True):
        row['media_ref']=row['media_ref'].replace(old,new)
        media['media_ref']=media['media_ref'].replace(old,new)
        media['path']=media['path'].replace(old,new)
    validate_adapter_request_shape(req)
    payload=canonical_adapter_request_shape_bytes(req)
    (DEST/'bundle').mkdir(parents=True)
    (DEST/'request.json').write_bytes(payload)
    hashes=[]
    for i,media in enumerate(req['media']):
        path=DEST/'bundle'/media['path']; path.parent.mkdir(parents=True,exist_ok=True)
        scene('room' if i<3 else 'mountain').save(path,format='PNG')
        path.chmod(0o444);hashes.append(sha(path))
    assert len(set(hashes[:3]))==len(set(hashes[3:]))==1 and hashes[0]!=hashes[3]
    (DEST/'result.json').write_text(json.dumps({'state':'pass','image_sha256s':hashes,'scope':'synthetic_scene_change_input_only'},sort_keys=True,indent=2))
    print(json.dumps({'state':'pass','before_sha256':hashes[0],'after_sha256':hashes[3]},sort_keys=True))

if __name__=='__main__': main()

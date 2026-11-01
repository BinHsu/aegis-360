#!/usr/bin/env python3
"""Create a four-view cyclic permutation control with identical tile content."""
import hashlib
import json
from pathlib import Path
import sys
from PIL import Image,ImageDraw
REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from aegis360.sparse_story_runner_contract import canonical_adapter_request_shape_bytes,validate_adapter_request_shape
ROOT=Path('/Volumes/T7/aegis-360-items')
SOURCE=ROOT/'build/stage-a-qwen-scene-step-v1'
DEST=ROOT/'build/stage-a-qwen-rotation-control-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tile(k):
    image=Image.new('RGB',(480,270),(108,177,224));d=ImageDraw.Draw(image)
    d.rectangle((0,185,479,269),fill=(91,145,82))
    d.ellipse((355,20,415,80),fill=(252,226,107))
    if k==0:
        d.polygon([(20,185),(150,50),(290,185)],fill=(95,112,133))
        d.polygon([(130,75),(150,50),(170,75)],fill=(238,239,242))
    elif k==1:
        d.rectangle((215,105,235,230),fill=(94,66,44))
        for box in ((165,55,285,145),(178,30,272,115),(190,15,260,85)):
            d.ellipse(box,fill=(35,104,57))
    elif k==2:
        d.rectangle((115,105,355,215),fill=(188,102,76))
        d.polygon([(95,110),(235,35),(375,110)],fill=(117,70,61))
        d.rectangle((205,155,260,215),fill=(67,64,56))
    else:
        d.polygon([(0,205),(135,182),(270,210),(480,185),(480,269),(0,269)],fill=(65,126,173))
        d.polygon([(0,255),(180,215),(250,218),(110,269)],fill=(183,164,109))
    return image

def compose(order):
    out=Image.new('RGB',(960,540))
    for i,k in enumerate(order):out.paste(tile(k),((i%2)*480,(i//2)*270))
    return out

def main():
    if DEST.exists():raise SystemExit('rotation stage exists')
    prior=json.loads((SOURCE/'result.json').read_text())
    if prior['state']!='pass':raise SystemExit('source fixture unverified')
    req=json.loads((SOURCE/'request.json').read_text())
    old=req['packet_id'];new='packet-'+'a'*20
    req['packet_id']=new;req['projection']['packet_id']=new
    for row,media in zip(req['projection']['rows'],req['media'],strict=True):
        row['media_ref']=row['media_ref'].replace(old,new)
        media['media_ref']=media['media_ref'].replace(old,new)
        media['path']=media['path'].replace(old,new)
    validate_adapter_request_shape(req)
    (DEST/'bundle').mkdir(parents=True)
    (DEST/'request.json').write_bytes(canonical_adapter_request_shape_bytes(req))
    before=compose((0,1,2,3));after=compose((1,2,3,0))
    hashes=[]
    for i,media in enumerate(req['media']):
        path=DEST/'bundle'/media['path'];path.parent.mkdir(parents=True,exist_ok=True)
        (before if i<3 else after).save(path,format='PNG');path.chmod(0o444);hashes.append(sha(path))
    assert len(set(hashes[:3]))==len(set(hashes[3:]))==1 and hashes[0]!=hashes[3]
    (DEST/'result.json').write_text(json.dumps({'state':'pass','image_sha256s':hashes,
       'scope':'synthetic_view_order_input_only','tile_order_before':[0,1,2,3],
       'tile_order_after':[1,2,3,0]},sort_keys=True,indent=2))
    print(json.dumps({'state':'pass','before_sha256':hashes[0],'after_sha256':hashes[3]},sort_keys=True))
if __name__=='__main__':main()

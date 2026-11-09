#!/usr/bin/env python3
"""Freeze local labels and five independent review requests before inference."""
import hashlib,json
import os
from pathlib import Path


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value
ROOT=Path('/Volumes/T7/aegis-360-items/build/stage-a-two-source-nov09')
CASES=[('nbl',1,'same','same underwater structures and ongoing diving'),('nbl',2,'same','same underwater mockup and diving'),('anitkabir',2,'changed','outside steps and plaza switch to enclosed hall'),('anitkabir',3,'same','same courtyard and colonnades under rotation'),('anitkabir',4,'same','same marble hall, windows and visitors under rotation')]
PROMPT='''Judge only central before/after images, each a 2x2 four-cardinal montage. early_near and late_near are context only; never substitute context for an unreadable center. First match static landmarks across all tiles allowing rotation. Return JSON with center_relation same/changed/unclear, capture_artifact present/absent/unclear, shared_landmarks, place_before, place_after, activity_before, activity_after, evidence, uncertainty. Relation changed requires a visibly different underlying place or activity, not just camera rotation/relocation with unresolved place. Same event identity alone does not establish same place. For artifact assess either center image for a duplicated/torn seam, severe geometric stretching, missing stripe or frame dropout. Montage borders and overlapping views are not damage; color/exposure changes or water bubbles alone are not damage. Do not infer unsampled frames/audio, metadata or expected labels. No tools.'''
def main():
 out=ROOT/'review';out.mkdir(exist_ok=False)
 labels={'excluded':[{'source':'anitkabir','case':1,'reason':'after center is whiteout; relation and damage cannot be established'}],'cases':[]}
 for n,(source,case,relation,reason) in enumerate(CASES,1):
  labels['cases'].append(dict(id=n,source=source,case=case,relation=relation,artifact='absent',reason=reason))
  images=[]
  for label in ('early_near','before','after','late_near'):
   p=ROOT/source/'packets'/f'case-{case:02d}-{label}.png';data=p.read_bytes()
   images.append(dict(label=label,path=str(p),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
  req=dict(schema='aegis360.cursor-acp-direct-images.v1',account=review_account(),model='grok-4.7[context=256k,reasoning_effort=high,fast=true]',tool_policy='ask mode; reject every permission request; no client terminal or filesystem',prompt=PROMPT,images=images,run_name=f'run-{n}',batch='one request, no retry')
  h=hashlib.sha256(json.dumps(req,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  (out/f'manifest-{n}.json').write_text(json.dumps(dict(request=req,request_sha256=h),indent=2))
 (out/'local-labels.json').write_text(json.dumps(labels,indent=2))
 print('local labels',hashlib.sha256((out/'local-labels.json').read_bytes()).hexdigest())
if __name__=='__main__':main()

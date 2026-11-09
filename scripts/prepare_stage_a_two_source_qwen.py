#!/usr/bin/env python3
"""Bind frozen, independently supported packets to anonymous native requests."""
import copy,hashlib,json,shutil
from pathlib import Path
from PIL import Image
ROOT=Path('/Volumes/T7/aegis-360-items')
STAGE=ROOT/'build/stage-a-two-source-nov09'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 labels=STAGE/'review/local-labels.json'
 if sha(labels)!='eb83d85df984e247980cb2eb9dea3f14e87a66eb41d6ea13df55dcca163b9431':raise SystemExit('labels changed')
 out=STAGE/'qwen-input';out.mkdir(exist_ok=False)
 template=json.loads((ROOT/'build/stage-a-qwen-narrow-pilot-input-v1/case-03/request.json').read_text())
 manifest=[]
 for item in json.loads(labels.read_text())['cases']:
  n=item['id'];grok=STAGE/f'review/run-{n}/result.json';g=json.loads(grok.read_text())
  if g['state']!='complete' or g['tool_seen']:raise SystemExit('review invalid')
  answer=json.loads(g['response_text'])
  if answer['center_relation']!=item['relation'] or answer['capture_artifact']!=item['artifact']:raise SystemExit('label disagreement')
  case=f'case-{n:02d}';packet='packet-'+f'{91100000000000000000+n:020d}'
  dest=out/case;bundle=dest/'bundle/media'/packet;bundle.mkdir(parents=True)
  hashes=[]
  for i,label in enumerate(('early_far','early_near','before','after','late_near','late_far'),1):
   source=STAGE/item['source']/'packets'/f'case-{item["case"]:02d}-{label}.png'
   p=bundle/f'row-{i:02d}.png';shutil.copyfile(source,p)
   with Image.open(p) as im:
    if im.size!=(960,540) or im.mode!='RGB':raise SystemExit('image shape')
   hashes.append(sha(p));p.chmod(0o444)
  req=copy.deepcopy(template);req['packet_id']=packet;req['projection']['packet_id']=packet
  for i,row in enumerate(req['projection']['rows'],1):row['media_ref']=f'media/{packet}/row-{i:02d}.png'
  for i,row in enumerate(req['media'],1):row['media_ref']=f'media/{packet}/row-{i:02d}.png';row['path']=row['media_ref']
  (dest/'request.json').write_text(json.dumps(req,sort_keys=True,separators=(',',':')))
  (dest/'result.json').write_text(json.dumps(dict(state='pass',image_sha256s=hashes,grok_sha256=sha(grok)),sort_keys=True))
  manifest.append(dict(case=case,request_sha256=sha(dest/'request.json'),result_sha256=sha(dest/'result.json')))
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
 print('input_manifest_sha256',sha(out/'manifest.json'))
if __name__=='__main__':main()

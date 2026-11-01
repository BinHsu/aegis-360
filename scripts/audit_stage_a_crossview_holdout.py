#!/usr/bin/env python3
"""Verify the frozen 36-PNG snapshot and create local-only QA sheets on T7."""
import hashlib
import json
from pathlib import Path
from PIL import Image
ROOT=Path('/Volumes/T7/aegis-360-items/build/stage-a-crossview-holdout-v1')
SNAP=ROOT/'snapshot';OUT=ROOT/'qa'
LABELS=('early_far','early_near','before','after','late_near','late_far')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    if OUT.exists():raise SystemExit('QA output already exists')
    manifest=json.loads((ROOT/'snapshot-manifest.json').read_text())
    rows={r['name']:r for r in manifest['files']}
    expected={f'case-{n:02d}-{label}.png' for n in range(1,7) for label in LABELS}|{'prompt.txt','ATTRIBUTION.txt'}
    if set(rows)!=expected:raise SystemExit('snapshot file set mismatch')
    for name,row in rows.items():
        path=SNAP/name
        if path.is_symlink() or not path.is_file() or sha(path)!=row['sha256'] or path.stat().st_size!=row['bytes'] or path.stat().st_mode&0o777!=0o444:
            raise SystemExit(f'snapshot file mismatch: {name}')
        if name.endswith('.png'):
            with Image.open(path) as img:
                if img.format!='PNG' or img.size!=(640,360) or img.mode not in ('RGB','RGBA'):
                    raise SystemExit(f'PNG shape mismatch: {name}')
    OUT.mkdir()
    sheets=[]
    for n in range(1,7):
        sheet=Image.new('RGB',(1920,720))
        for i,label in enumerate(LABELS):
            with Image.open(SNAP/f'case-{n:02d}-{label}.png') as image:
                sheet.paste(image.convert('RGB'),((i%3)*640,(i//3)*360))
        path=OUT/f'case-{n:02d}-qa.png';sheet.save(path,format='PNG');path.chmod(0o444)
        sheets.append({'case_id':f'case-{n:02d}','sha256':sha(path)})
    result={'state':'pass','png_count':36,'file_count':38,'qa_sheets':sheets,
            'snapshot_manifest_sha256':sha(ROOT/'snapshot-manifest.json')}
    (OUT/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2))
    print(json.dumps({'state':'pass','png_count':36,'file_count':38,'snapshot_manifest_sha256':result['snapshot_manifest_sha256']},sort_keys=True))
if __name__=='__main__':main()

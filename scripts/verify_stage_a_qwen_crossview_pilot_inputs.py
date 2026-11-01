#!/usr/bin/env python3
"""Audit the six frozen resized pilot inputs and publish per-case input proof."""
import hashlib
import json
from pathlib import Path
from PIL import Image
ROOT=Path('/Volumes/T7/aegis-360-items')
BASE=ROOT/'build/stage-a-qwen-crossview-pilot-input-v1'
REVIEW=ROOT/'build/stage-a-crossview-holdout-v1/snapshot'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    for n in range(1,7):
        case=f'case-{n:02d}';stage=BASE/case
        rows=json.loads((stage/'input-manifest.json').read_text())['rows']
        if len(rows)!=6 or (stage/'result.json').exists(): raise SystemExit('input proof exists or row count wrong')
        for row in rows:
            source=REVIEW/row['source_name'];copy=stage/'bundle'/row['path']
            if sha(source)!=row['source_sha256'] or sha(copy)!=row['copy_sha256']:
                raise SystemExit('input hash mismatch')
            with Image.open(copy) as image:
                if image.size!=(960,540) or image.format!='PNG': raise SystemExit('copy shape mismatch')
        (stage/'result.json').write_text(json.dumps({'state':'pass','image_sha256s':[r['copy_sha256'] for r in rows],
                                                     'scope':'resized_blinded_center_input_only'},sort_keys=True,indent=2))
    print(json.dumps({'state':'pass','cases':6},sort_keys=True))
if __name__=='__main__':main()

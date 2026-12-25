#!/usr/bin/env python3
"""Reuse immutable v1 references and thresholds for the isolated processor patch."""
import hashlib
import json
from pathlib import Path
import shutil

REPO = Path(__file__).resolve().parents[1]
BASE = Path('/Volumes/T7/aegis-360-items/build')
OLD = BASE / 'stage-a-pixel-parity-v1'
ROOT = BASE / 'stage-a-pixel-parity-v2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = json.loads((OLD / 'manifest.json').read_text())
    if sha(OLD / 'manifest.json') != 'd5059d8fc928cf820e62283c68845e2d7c8556b80bb19dcf466ce4c41af24b87':
        raise ValueError('original freeze changed')
    for row in manifest['rows']:
        if sha(OLD / row['reference_file']) != row['reference_sha256']:
            raise ValueError('reference changed')
    if sha(OLD / 'gray128.png') != manifest['rows'][-1]['source_sha256']:
        raise ValueError('gray source changed')
    ROOT.mkdir(mode=0o700)
    (ROOT / 'native').mkdir(mode=0o700)
    for name in {row['reference_file'] for row in manifest['rows']} | {'gray128.png'}:
        shutil.copy2(OLD / name, ROOT / name)
    spec = json.loads((OLD / 'spec.json').read_text())
    spec.update(gray_path=str(ROOT / 'gray128.png'), output_root=str(ROOT / 'native'))
    (ROOT / 'spec.json').write_text(json.dumps(spec, sort_keys=True)+'\n')
    manifest['spec_sha256'] = sha(ROOT / 'spec.json')
    manifest['source_sha256'] = {name: sha(REPO / name) for name in (
        'scripts/prepare_stage_a_pixel_parity_v2.py', 'scripts/build_stage_a_pixel_parity_v2.py',
        'tools/stage_a_vlm/StageAPixelParityV2Main.swift')}
    manifest['parent_manifest_sha256'] = sha(OLD / 'manifest.json')
    manifest['patch_receipt_sha256'] = sha(BASE / 'stage-a-qwen-pillow-packages-v1/patch-receipt.json')
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, sort_keys=True, indent=2)+'\n')
    print('Prepared seven unchanged reference rows and thresholds')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Freeze the center-pair semantic prompt tree without altering model assets."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape, validate_asset_tree
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes

SOURCE = REPO / 'prompts/stage-a-qwen-crossview-relation-v1'
DEST = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-crossview-relation-prompt-v1')
MANIFEST = REPO / 'docs/experiments/stage-a-qwen-crossview-relation-v1-manifest.json'
EXPECTED = {'prompt.txt':'ac89c079c398a3032d8166b20ce77cc06977caab2757ccb1b5c9f2e2096f04df',
            'raw-observation-schema.json':'280ce986fca870f13902789e26698c1b5f686d68cfce0ea1388b0608e35adb25'}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    if DEST.exists() or MANIFEST.exists():
        raise SystemExit('freeze already exists')
    if {p.name for p in SOURCE.iterdir()} != set(EXPECTED):
        raise SystemExit('unexpected prompt files')
    if any(sha(SOURCE / name) != value for name,value in EXPECTED.items()):
        raise SystemExit('prompt source changed')
    DEST.mkdir(parents=True)
    for name in EXPECTED:
        shutil.copyfile(SOURCE / name, DEST / name)
        (DEST / name).chmod(0o444)
    DEST.chmod(0o555)
    observed = _observe_asset_manifest_shape(root=DEST, asset_kind='prompt_schema')
    proof = validate_asset_tree(manifest=observed, root=DEST)
    try:
        data = canonical_asset_manifest_shape_bytes(proof.manifest())
    finally:
        proof.close()
    MANIFEST.write_bytes(data)
    print(json.dumps({'manifest_sha256': hashlib.sha256(data).hexdigest()}, sort_keys=True))

if __name__ == '__main__':
    main()

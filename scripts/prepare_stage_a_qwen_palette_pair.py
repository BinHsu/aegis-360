#!/usr/bin/env python3
"""Freeze the Qwen model and one-field two-image prompt trees on T7."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape, validate_asset_tree
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes


ROOT = Path('/Volumes/T7/aegis-360-items')
SOURCE_MODEL = ROOT / 'models/qwen3-vl-4b-instruct-mlx-4bit'
MODEL = ROOT / 'build/stage-a-qwen-model-runtime-v1'
PROMPT_SOURCE = REPO / 'prompts/stage-a-qwen-palette-pair-v1'
PROMPT = ROOT / 'build/stage-a-qwen-palette-pair-prompt-v1'
MODEL_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-model-v1-manifest.json'
PROMPT_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-palette-pair-v1-manifest.json'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def freeze(root: Path, kind: str, manifest_path: Path) -> str:
    observed = _observe_asset_manifest_shape(root=root, asset_kind=kind)
    proof = validate_asset_tree(manifest=observed, root=root)
    try:
        data = canonical_asset_manifest_shape_bytes(proof.manifest())
    finally:
        proof.close()
    manifest_path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if MODEL.exists() or MODEL_MANIFEST.exists() or PROMPT_MANIFEST.exists():
        raise SystemExit('asset freeze already exists; inspect before retry')
    upstream = json.loads((ROOT / 'build/stage-a-qwen-upstream-content-v1/result.json').read_text())
    audit = json.loads((ROOT / 'build/stage-a-qwen-load-audit-v1/result.json').read_text())
    if upstream['state'] != 'pass' or audit['state'] != 'post_load_artifact_audit_pass':
        raise SystemExit('model source or load audit not verified')
    if sha(PROMPT_SOURCE / 'prompt.txt') != 'f53d2344863031ad6dc5a598a5951f13258875a0e6d008fc3d992fced37ee56f':
        raise SystemExit('prompt changed')
    if sha(PROMPT_SOURCE / 'raw-observation-schema.json') != '65867aaca8d6ea67621ecf3ed365e8d6cb11abdce8a6a29b0eb8383df71256c2':
        raise SystemExit('schema changed')
    if PROMPT.exists():
        if {p.name for p in PROMPT.iterdir()} != {'prompt.txt', 'raw-observation-schema.json'}:
            raise SystemExit('partial prompt tree changed')
        for name in ('prompt.txt', 'raw-observation-schema.json'):
            if sha(PROMPT / name) != sha(PROMPT_SOURCE / name):
                raise SystemExit('partial prompt copy changed')
    else:
        PROMPT.mkdir(parents=True)
        for name in ('prompt.txt', 'raw-observation-schema.json'):
            shutil.copyfile(PROMPT_SOURCE / name, PROMPT / name)
            (PROMPT / name).chmod(0o444)
        PROMPT.chmod(0o555)
    records = {r['file']: r for r in upstream['checked']}
    names = sorted(set(records) - {'.gitattributes', 'README.md'})
    if len(names) != 14:
        raise SystemExit('unexpected runtime model file list')
    MODEL.mkdir(parents=True)
    for name in names:
        source = SOURCE_MODEL / name
        if sha(source) != records[name]['local_sha256']:
            raise SystemExit('upstream-verified source changed')
        destination = MODEL / name
        shutil.copyfile(source, destination)
        destination.chmod(0o444)
        if sha(destination) != records[name]['local_sha256']:
            raise SystemExit('runtime model copy changed')
    MODEL.chmod(0o555)
    model_hash = freeze(MODEL, 'model', MODEL_MANIFEST)
    prompt_hash = freeze(PROMPT, 'prompt_schema', PROMPT_MANIFEST)
    print(json.dumps({'model_manifest_sha256': model_hash,
                      'prompt_manifest_sha256': prompt_hash}, sort_keys=True))


if __name__ == '__main__':
    main()

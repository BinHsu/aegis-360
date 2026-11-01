#!/usr/bin/env python3
"""Freeze the center-focused Stage A prompt and unchanged schema on T7."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import (  # noqa: E402
    _observe_asset_manifest_shape, validate_asset_tree,
)
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes  # noqa: E402


ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-prompt-v2'
SOURCE = REPO / 'prompts/sparse-story-stage-a-v2'
MANIFEST = REPO / 'docs/experiments/stage-a-prompt-v2-manifest.json'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    if STAGE.exists() or MANIFEST.exists():
        raise SystemExit('prompt v2 stage or manifest exists; inspect before retry')
    if sha(SOURCE / 'prompt.txt') != 'a5a18278fa9b65e3884f2cfb8999bec467e56a2d158c559bf466fecc23659a8a':
        raise SystemExit('candidate prompt changed')
    if sha(SOURCE / 'raw-observation-schema.json') != sha(
            REPO / 'prompts/sparse-story-stage-a-v1/raw-observation-schema.json'):
        raise SystemExit('schema changed')
    STAGE.mkdir(parents=True)
    for name in ('prompt.txt', 'raw-observation-schema.json'):
        destination = STAGE / name
        shutil.copyfile(SOURCE / name, destination)
        destination.chmod(0o444)
        if sha(destination) != sha(SOURCE / name):
            raise SystemExit('freeze copy changed')
    STAGE.chmod(0o555)
    observed = _observe_asset_manifest_shape(root=STAGE, asset_kind='prompt_schema')
    proof = validate_asset_tree(manifest=observed, root=STAGE)
    try:
        value = proof.manifest()
    finally:
        proof.close()
    MANIFEST.write_bytes(canonical_asset_manifest_shape_bytes(value))
    print(json.dumps({'root_tree_sha256': value['root_tree_sha256'],
                      'manifest_sha256': sha(MANIFEST)}, sort_keys=True))


if __name__ == '__main__':
    main()

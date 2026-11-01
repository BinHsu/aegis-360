#!/usr/bin/env python3
"""Freeze and run the one-field synthetic single-composite-image palette diagnostic once."""

from __future__ import annotations

import hashlib
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys

import run_stage_a_prompt_v2_sensitivity as base


SOURCE = base.REPO / 'prompts/stage-a-palette-composite-v1'
PROMPT = base.ROOT / 'build/stage-a-palette-composite-v1'
STAGE = base.ROOT / 'build/stage-a-palette-composite-results-v1'
ADAPTER = base.ROOT / 'build/stage-a-center-pair-composite-adapter-v1/runtime/stage-a-center-pair-composite-adapter'
MANIFEST = base.REPO / 'docs/experiments/stage-a-palette-composite-v1-manifest.json'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze() -> None:
    if PROMPT.exists() or MANIFEST.exists():
        raise SystemExit('frozen prompt or manifest exists; inspect before retry')
    sys.path.insert(0, str(base.REPO / 'src'))
    from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape, validate_asset_tree
    from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes
    PROMPT.mkdir(parents=True)
    for name in ('prompt.txt', 'raw-observation-schema.json'):
        shutil.copyfile(SOURCE / name, PROMPT / name)
        (PROMPT / name).chmod(0o444)
    PROMPT.chmod(0o555)
    observed = _observe_asset_manifest_shape(root=PROMPT, asset_kind='prompt_schema')
    proof = validate_asset_tree(manifest=observed, root=PROMPT)
    try:
        MANIFEST.write_bytes(canonical_asset_manifest_shape_bytes(proof.manifest()))
    finally:
        proof.close()
    print(json.dumps({'prompt_sha256': sha(PROMPT / 'prompt.txt'),
                      'schema_sha256': sha(PROMPT / 'raw-observation-schema.json'),
                      'manifest_sha256': sha(MANIFEST)}, sort_keys=True))


def run(variant: str) -> int:
    base.STAGE = STAGE
    base.PROMPT = PROMPT
    base.ADAPTER = ADAPTER
    base.PROMPT_MANIFEST = MANIFEST
    base.REQUIRE_TRANSITION_CONTRADICTS = False
    if variant == 'palette_step':
        prior = STAGE / 'static/result.json'
        if not prior.is_file() or json.loads(prior.read_text())['state'] == 'operational_fail':
            raise SystemExit('static operational gate has not passed')
    # The base runner owns input hash checks, network denial, resource bounds,
    # one-shot output creation, and raw output retention. Replace only its
    # observation classifier with this one-field contract.
    def classify(raw: bytes):
        try:
            value = json.loads(raw)
            if type(value) is not dict or set(value) != {'palette_relation'}:
                raise ValueError('expected exactly palette_relation')
            if value['palette_relation'] not in ('same', 'changed', 'unclear'):
                raise ValueError('invalid palette_relation')
            return value, value['palette_relation'], None
        except (ValueError, UnicodeDecodeError) as error:
            return None, None, str(error)
    base.parse_validated_observation = classify
    # Base predicate is defined for eleven fields; use a proxy dictionary so
    # its operational checks remain intact, then audit the actual one-field
    # classification from the retained output below.
    original = base.parse_validated_observation
    def bridge(raw: bytes):
        value, label, error = original(raw)
        if value is None:
            return None, None, error
        synthetic = {'activity_relation': 'same', 'setting_relation': 'same',
                     'viewpoint_change': 'absent', 'foreground_rearrangement': 'absent',
                     'capture_or_projection_artifact': 'absent',
                     'transition_support': 'contradicts',
                     'exposure_or_palette_change': 'absent' if label == 'same' else 'present'}
        return synthetic, label, None
    base.parse_validated_observation = bridge
    sys.argv = [sys.argv[0], variant]
    with contextlib.redirect_stdout(io.StringIO()):
        base.main()
    result_path = STAGE / variant / 'result.json'
    result = json.loads(result_path.read_text())
    raw = (STAGE / variant / 'stdout.bin').read_bytes()
    value, label, error = original(raw) if result['exit_code'] == 0 else (None, None, None)
    operational = result['state'] != 'operational_fail'
    expected = 'same' if variant == 'static' else 'changed'
    result.update(observation=value, event_class=None, validation_error=error,
                  expected_palette_relation=expected,
                  state=('sensitivity_pass' if operational and label == expected else
                         'semantic_reject' if operational else 'operational_fail'))
    result_path.write_text(json.dumps(result, sort_keys=True, indent=2))
    print(json.dumps(result, sort_keys=True))
    return 0 if result['state'] == 'sensitivity_pass' else 1


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == 'freeze':
        freeze()
    elif len(sys.argv) == 2 and sys.argv[1] in ('static', 'palette_step'):
        raise SystemExit(run(sys.argv[1]))
    else:
        raise SystemExit('usage: run_stage_a_palette_composite.py freeze|static|palette_step')

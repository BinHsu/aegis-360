#!/usr/bin/env python3
"""Freeze the 8B visible-state diagnostic v3 from retained bytes; no model execution."""
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes, sha256 as request_sha256
from aegis360.sparse_story_media_tree import publish_sanitized_bundle
from audit_stage_a_qwen8b_visible_state_diagnostic_v3 import (
    ROOT, STAGE, FREEZE, ORDER, MODEL, STOPS, PRIOR_FAILED, host_snapshot, sha, read, require, verify_inputs)


def write_json(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


EXTRA_SOURCES = (
    'scripts/run_stage_a_guided_real_smoke_v3.py',
    'scripts/prepare_stage_a_qwen8b_visible_state_diagnostic_v3.py',
    'scripts/run_stage_a_qwen8b_visible_state_diagnostic_v3.py',
    'scripts/audit_stage_a_qwen8b_visible_state_diagnostic_v3.py',
    'tests/test_stage_a_qwen8b_visible_state_diagnostic_v3.py',
    'docs/experiments/stage-a-qwen8b-visible-state-diagnostic-freeze-v1.json',
    'docs/experiments/stage-a-qwen8b-visible-state-diagnostic-freeze-v2.json',
    'prompts/stage-a-visible-state-v1/prompt.txt',
    'prompts/stage-a-visible-state-v1/raw-observation-schema.json',
    'docs/adr/0012-visible-state-observer-semantics.md',
    'docs/experiments/stage-a-visible-state-freeze-v1.json',
    'docs/experiments/stage-a-foreground-factorial-freeze-v1.json',
    'docs/experiments/stage-a-visible-state-blind-result-355.json',
    'docs/experiments/stage-a-visible-state-blind-decision355.md',
    'docs/experiments/stage-a-native-launcher-manifest-v1.json',
    'docs/experiments/stage-a-native-sentinel-manifest-v1.json',
)


def main():
    require(not STAGE.exists() and not FREEZE.exists(), 'existing diagnostic: inspect; never overwrite/retry')
    prior_docs = [read(path) for path in PRIOR_FAILED]
    for prior_doc in prior_docs:
        require(prior_doc.get('case') == 'B' and prior_doc.get('serial') == 'once'
                and prior_doc.get('state') == 'invalid' and prior_doc.get('monitor_stop_reason') == 'swap_limit',
                'prior attempt is not a failed B receipt')
    for name in EXTRA_SOURCES:
        require((REPO / name).is_file(), 'missing source: ' + name)
    base = ROOT / 'build'
    parent_path = REPO / 'docs/experiments/stage-a-visible-state-freeze-v1.json'
    parent = read(parent_path)
    retained_path = REPO / 'docs/experiments/stage-a-qwen4b-repaired-controls-freeze-v1.json'
    retained = read(retained_path)
    original = base / 'stage-a-foreground-factorial-v1'
    require(sha(original / 'construction.json') == parent['construction_sha256'], 'construction changed')
    require(sha(REPO / parent['candidate_path']) == parent['candidate_sha256'], 'prompt changed')
    require(sha(REPO / 'prompts/stage-a-visible-state-v1/raw-observation-schema.json') == parent['schema_sha256'], 'schema changed')
    require(sha(REPO / 'src/aegis360/sparse_story_semantics.py') == parent['binder_sha256'], 'binder changed')
    require(sha(REPO / 'docs/adr/0012-visible-state-observer-semantics.md') == parent['decision_sha256'], 'ADR changed')
    require(sha(REPO / 'docs/experiments/stage-a-foreground-factorial-freeze-v1.json') == parent['parent_freeze_sha256'], 'old freeze changed')
    for name, expected in retained['source_sha256'].items():
        require(sha(REPO / name) == expected, 'retained source changed: ' + name)
    require(retained['stops']['host_swap_rise_bytes'] == 5 * 1024**3
            and retained['stops']['sampled_rss_bytes'] == 8 * 1024**3
            and retained['stops']['wall_seconds'] == 120
            and retained['stops']['thermal'] == ['serious', 'critical']
            and retained['cache_limit_bytes'] == 268435456
            and STOPS['host_swap_rise_bytes'] == 8589934592, 'retained limits changed')
    model_manifest = REPO / 'docs/experiments/stage-a-qwen8b-model-v1-manifest.json'
    model = read(model_manifest)
    require(model['asset_kind'] == 'model' and model['entrypoint'] is None, '8B manifest kind changed')
    require(sha(model_manifest) == request_sha256(model), '8B model manifest is not request-canonical')
    require(not any(p.stat().st_mode & 0o222 for p in [MODEL, *MODEL.rglob('*')]), '8B model tree is writable')
    runtime = _observe_asset_manifest_shape(root=base / 'stage-a-qwen-repaired-adapter-v1/runtime',
                 asset_kind='runtime', entrypoint='stage-a-qwen-repaired-adapter-v1')
    require(runtime == retained['runtime_manifest'], 'native runtime changed')
    require(_observe_asset_manifest_shape(root=MODEL,
                 asset_kind=model['asset_kind'], entrypoint=model['entrypoint']) == model, '8B model assets changed')
    parity = base / 'stage-a-pixel-parity-v2/audit.json'
    require(sha(parity) == retained['pixel_audit_sha256'] and read(parity)['state'] == 'pass', 'pixel prerequisite')
    construction = read(original / 'construction.json')
    for row in construction['cases']:
        for image in row['images']:
            require(sha(original / image['name']) == image['sha256'], 'retained PNG changed')
    # Reuse the retained synthetic role/index lineage; do not regenerate drawings.
    old_gate = base / 'stage-a-qwen-occlusion-controls-v1/static/private-input.json'
    old_controls = read(base / 'stage-a-qwen-occlusion-controls-v1/manifest.json')
    require(sha(base / 'stage-a-qwen-occlusion-controls-v1/manifest.json') == retained['controls_manifest_sha256'], 'old controls changed')
    require(sha(old_gate) == next(r for r in old_controls['cases'] if r['case'] == 'static')['private_input_sha256'], 'retained gate changed')
    gate = read(old_gate)
    refs = [r['media_ref'] for r in gate['index']['packets'][0]['projection']['rows']]
    require(len(refs) == 6, 'six rows required')
    original_stats = {str(p): {'size': p.stat().st_size, 'mtime_ns': p.stat().st_mtime_ns, 'sha256': sha(p)}
                      for p in original.iterdir() if p.is_file()}
    STAGE.mkdir(mode=0o700)
    prompt_root = STAGE / 'prompt_schema'; prompt_root.mkdir()
    for name in ('prompt.txt', 'raw-observation-schema.json'):
        dest = prompt_root / name
        dest.write_bytes((REPO / 'prompts/stage-a-visible-state-v1' / name).read_bytes())
        dest.chmod(0o444)
    prompt_root.chmod(0o555)
    prompt_manifest = _observe_asset_manifest_shape(root=prompt_root, asset_kind='prompt_schema')
    (STAGE / 'prompt-manifest.json').write_bytes(canonical_asset_manifest_shape_bytes(prompt_manifest))
    controls = []
    for case in ORDER:
        source = STAGE / case; source.mkdir(); (source / 'raw').mkdir()
        images = next(r for r in construction['cases'] if r['case'] == case)['images']
        image_names = [images[0]['name']] * 3 + [images[1]['name']] * 3
        payloads = [(ref, (original / name).read_bytes()) for ref, name in zip(refs, image_names)]
        for n, (_, data) in enumerate(payloads):
            (source / 'raw' / f'row-{n+1:02d}.png').write_bytes(data)
        media = publish_sanitized_bundle(**gate, payloads=payloads, destination=source / 'bundle')
        (source / 'media-result.json').write_bytes(media)
        (source / 'private-input.json').write_bytes(old_gate.read_bytes())
        controls.append({'case': case, 'expected': parent['author_vectors'][case]['expected_class'],
            'expected_fields': parent['author_vectors'][case]['expected_fields'],
            'image_sha256s': [sha(source / 'bundle' / ref) for ref in refs],
            'retained_image_names': image_names,
            'private_input_sha256': sha(source / 'private-input.json'),
            'media_result_sha256': sha(source / 'media-result.json')})
    write_json(STAGE / 'manifest.json', {'schema_version': 'aegis360.local-composition-diagnostic.v1', 'cases': controls})
    sources = set(retained['source_sha256'])
    sources.update(str(p.relative_to(REPO)) for p in (REPO / 'src/aegis360').glob('sparse_story_*.py'))
    sources.update(EXTRA_SOURCES)
    sources.update([str(model_manifest.relative_to(REPO)), str(retained_path.relative_to(REPO))])
    evidence = [parity, original / 'construction.json', old_gate,
                base / 'stage-a-qwen-occlusion-controls-v1/manifest.json']
    evidence += [original / img['name'] for row in construction['cases'] for img in row['images']]
    frozen = {'schema_version': 'aegis360.local-composition-diagnostic-freeze.v1',
        'purpose': 'diagnostic_only', 'acceptance_authority': False,
        'sequence': list(ORDER), 'max_inference_calls': 4, 'retries': 0,
        'semantic_admission': 'Valid semantic misses are retained and permit the next diagnostic case only.',
        'operational_admission': 'Any transport, isolation, receipt, provenance or resource failure stops.',
        'failed_blind_gate': '355 remains rejected evidence, never a passing certificate.',
        'runtime_manifest': runtime, 'model_manifest_sha256': sha(model_manifest),
        'cache_limit_bytes': retained['cache_limit_bytes'], 'stops': dict(STOPS),
        'decoding': retained['decoding'], 'decision_review': parent['decision_review'],
        'original_file_stats': original_stats,
        'prior_failed_attempts': [{'path': str(path), 'sha256': sha(path), 'case': 'B',
            'serial': 'once', 'state': doc['state'], 'monitor_stop_reason': doc['monitor_stop_reason']}
            for path, doc in zip(PRIOR_FAILED, prior_docs)],
        'host_at_freeze': host_snapshot(),
        'source_sha256': {p: sha(REPO / p) for p in sorted(sources)},
        'evidence_sha256': {str(p): sha(p) for p in evidence},
        'stage_sha256': {str(p.relative_to(STAGE)): sha(p) for p in STAGE.rglob('*') if p.is_file()}}
    write_json(FREEZE, frozen)
    (STAGE / 'freeze.sha256').write_text(sha(FREEZE) + '\n')
    for p in STAGE.rglob('*'):
        if p.is_file():
            p.chmod(0o444)
    verify_inputs()
    print(json.dumps({'state': 'prepared', 'model_calls': 0, 'freeze_sha256': sha(FREEZE)}))


if __name__ == '__main__':
    main()

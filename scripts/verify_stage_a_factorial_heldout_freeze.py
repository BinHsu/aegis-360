#!/usr/bin/env python3
"""Recompute the held-out factorial freeze from disk. No model calls and no network."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import sys


REPO = Path(__file__).resolve().parents[1]
STAGE = Path('/Volumes/T7/aegis-360-items/build/stage-a-factorial-heldout-v1')
FREEZE_PATH = REPO / 'docs/experiments/stage-a-factorial-heldout-freeze-v1.json'
SEAL_PATH = REPO / 'docs/experiments/stage-a-factorial-heldout-freeze-v1.sha256'
STAGE_FREEZE = STAGE / 'freeze/stage-a-factorial-heldout-freeze-v1.json'
STAGE_SEAL = STAGE / 'freeze/stage-a-factorial-heldout-freeze-v1.sha256'
SNAPSHOT = STAGE / 'blind-snapshot'
PRIVATE = STAGE / 'private'
RECORDS = PRIVATE / 'blind-records'
RUNTIME = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-repaired-adapter-v1/runtime')
FOURB_FREEZE = REPO / 'docs/experiments/stage-a-visible-state-local-diagnostic-freeze-v1.json'

PROMPT = REPO / 'prompts/stage-a-visible-state-v1/prompt.txt'
SCHEMA = REPO / 'prompts/stage-a-visible-state-v1/raw-observation-schema.json'
BINDER = REPO / 'src/aegis360/sparse_story_semantics.py'
THRESHOLDS = REPO / 'docs/experiments/stage-a-visible-state-freeze-v1.json'
ADR = REPO / 'docs/adr/0012-visible-state-observer-semantics.md'
DESIGN = REPO / 'docs/design/stage-a-factorial-heldout-v1.md'
MAPPING = REPO / 'scripts/stage_a_factorial_heldout_mapping.py'
MODEL_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-model-v1-manifest.json'

PINNED = {
    'prompt_sha256': '8258bef2d1f4e8ec389a81c0b2a94a00b45ee64be4222c270e1bf06d7133a519',
    'schema_sha256': '5f0f34a8fe3000f3ff92a0baae6f88f9e43255094e05d898eca677a36c14f32d',
    'binder_sha256': 'e34fd5c3b5f3cfba49b4b776b4e721d81393169942befcbf4cf7420b10dd894d',
    'thresholds_sha256': 'b87cc78d3e11dfb7c18221caaf39ea7ea66d664dace0223c356ba7ada6cb5143',
    'decision_sha256': '41bdf25d040a8f2917a9993137fa632bcdb6e59b920ecc5d1dad22c598a3b570',
    'mapping_sha256': 'a57edb5a2638d9cec8964370de7bbdbce30ee83e5e9e10fd8271ae68cf096824',
    'manifest_sha256': '749a00e02243c022bd24b4f04d2b57d0311579a3e706b8a89a7326dacd632f83',
    'model_manifest_sha256': '5fc8dd19cb669e115d112c303797cf11e6f4fded07af987d08c4e8772cd0fefb',
    'native_binary_sha256': '30b420300dc47d4a95a83ac2336239ee82d2d7505e86b6715190a97a5eb938f6',
    'metallib_sha256': '8f042bff23726e999c5f1a37a9acf454b057d7f42a4a7dbefd22d5a2b133ba59',
}
DECODING = (
    'unchanged GuidedGenerationLoop deterministic argmax; no stochastic sampling; '
    'maxTokens 512'
)
GIB = 1024 ** 3


class FreezeError(Exception):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def canonical_bytes(document) -> bytes:
    return json.dumps(document, indent=2, sort_keys=True).encode() + b'\n'


def load_json(path: Path):
    return json.loads(path.read_text())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FreezeError(message)


def analysis_rule_text() -> str:
    text = DESIGN.read_text()
    start = text.index(
        'Primary measure: per-case correctness of foreground_rearrangement')
    end = text.index('Secondary, reported but not decisive:')
    rule = text[start:end].strip('\n')
    for needle in ('H1 entanglement', 'H2 insensitivity', 'H3 compliant',
                   'p_same >= 0.75', 'p_repl <= 0.25', 'inconclusive'):
        require(needle in rule, f'analysis rule is missing {needle}')
    return rule


def shuffled_ids(seed: int) -> list[str]:
    ids = [f'c{index:02d}' for index in range(1, 41)]
    random.Random(seed).shuffle(ids)
    return ids


def labeling_caveat(consensus: dict) -> dict:
    partial = []
    viewpoint = []
    both_contradict_b0 = []
    for opaque_id in sorted(consensus):
        row = consensus[opaque_id]
        claude = row['claude']
        grok = row['grok']
        if claude.get('ts') != grok.get('ts'):
            require(row['cell'].endswith('B1') and 0 < row['rf'] < 1,
                    f'{opaque_id} transition disagreement is not a partial band')
            partial.append(opaque_id)
        if claude.get('vp') != grok.get('vp'):
            viewpoint.append(opaque_id)
        if (row['cell'].endswith('B0') and claude.get('ts') == 'contradicts'
                and grok.get('ts') == 'contradicts'):
            both_contradict_b0.append(opaque_id)
    require(len(partial) == 8, f'partial-band transition disagreements: {len(partial)}')
    require(len(viewpoint) == 1, f'viewpoint disagreements: {len(viewpoint)}')
    require(len(both_contradict_b0) == 20, f'B0 contradicts count: {len(both_contradict_b0)}')
    return {
        'b0_both_observers_transition_support': 'contradicts',
        'b0_case_count': 20,
        'b0_mapping_transition_support': 'insufficient',
        'b0_opaque_ids': both_contradict_b0,
        'mapping_unchanged': True,
        'not_gating': ['transition_support', 'viewpoint_change'],
        'partial_band_transition_disagreement_count': 8,
        'partial_band_transition_disagreement_ids': partial,
        'partial_band_transition_detail': (
            'On these eight partial-band cases the observers disagree with each '
            'other: Claude recorded insufficient and Grok recorded supports.'
        ),
        'text': (
            'Known labeling caveat. The mapping is not changed. Blind observers '
            'agreed with construction on foreground_rearrangement and '
            'setting_relation for 40/40 cases. They disagreed with each other on '
            'transition_support for 8 partial-band cases. They disagreed on '
            'viewpoint_change for 1 case. Both recorded transition_support='
            'contradicts on all 20 B0 cases, where the mapping says insufficient. '
            'viewpoint_change and transition_support are scored separately and '
            'are not gating.'
        ),
        'viewpoint_disagreement_count': 1,
        'viewpoint_disagreement_ids': viewpoint,
    }


def build_document(run_order_seed: int) -> dict:
    require(type(run_order_seed) is int and run_order_seed > 0, 'run-order seed')
    fourb = load_json(FOURB_FREEZE)
    require(fourb['decoding'] == DECODING, '4B decoding text changed')
    require(fourb['model_manifest_sha256'] == PINNED['model_manifest_sha256'],
            '4B model manifest pin changed')
    require(fourb['stops']['host_swap_rise_bytes'] == 5368709120, '4B swap stop')
    require(fourb['stops']['sampled_rss_bytes'] == 8589934592, '4B rss stop')
    require(fourb['stops']['wall_seconds'] == 120, '4B wall stop')
    runtime = fourb['runtime_manifest']
    binary = RUNTIME / 'stage-a-qwen-repaired-adapter-v1'
    metallib = RUNTIME / 'default.metallib'
    require(sha256_file(binary) == PINNED['native_binary_sha256'], 'native binary')
    require(sha256_file(metallib) == PINNED['metallib_sha256'], 'metallib')
    by_name = {entry['relative_path']: entry for entry in runtime['entries']}
    require(by_name['stage-a-qwen-repaired-adapter-v1']['sha256']
            == PINNED['native_binary_sha256'], 'runtime manifest binary')
    require(by_name['default.metallib']['sha256'] == PINNED['metallib_sha256'],
            'runtime manifest metallib')
    rule = analysis_rule_text()
    permutation = load_json(PRIVATE / 'permutation.json')
    opaque_to_internal = permutation['opaque_to_internal']
    require(set(opaque_to_internal) == {f'c{index:02d}' for index in range(1, 41)},
            'permutation ids')
    consensus = load_json(RECORDS / '1103-consensus-847.json')
    require(set(consensus) == set(opaque_to_internal), 'consensus ids')
    caveat = labeling_caveat(consensus)
    cases = []
    for opaque_id in sorted(opaque_to_internal):
        internal_id = opaque_to_internal[opaque_id]
        params = load_json(PRIVATE / 'cases' / internal_id / 'params.json')
        truth = params['expected_truth']
        kind = params['case_kind']
        require(kind in ('main', 'stratum_s'), kind)
        require(consensus[opaque_id]['consensus'] is True, f'{opaque_id} not consensus')
        require(consensus[opaque_id]['truth']['fg']
                == truth['foreground_rearrangement'], opaque_id)
        require(consensus[opaque_id]['truth']['setting']
                == truth['setting_relation'], opaque_id)
        cases.append({
            'cell': params['cell'],
            'expected_class': truth['expected_class'],
            'expected_fields': truth['raw_observation'],
            'in_h1_h3_decision': kind == 'main',
            'internal_id': internal_id,
            'kind': kind,
            'opaque_id': opaque_id,
        })
    order = []
    by_opaque = {case['opaque_id']: case for case in cases}
    for opaque_id in shuffled_ids(run_order_seed):
        case = by_opaque[opaque_id]
        order.append({
            'cell': case['cell'],
            'in_h1_h3_decision': case['in_h1_h3_decision'],
            'internal_id': case['internal_id'],
            'kind': case['kind'],
            'opaque_id': opaque_id,
        })
    pngs = {}
    for path in sorted(SNAPSHOT.rglob('*.png')):
        pngs[path.relative_to(SNAPSHOT).as_posix()] = sha256_file(path)
    records = {
        path.name: sha256_file(path) for path in sorted(RECORDS.iterdir()) if path.is_file()
    }
    return {
        'acceptance_authority': False,
        'analysis_rule': {'sha256': sha256_text(rule), 'text': rule},
        'binder_sha256': PINNED['binder_sha256'],
        'blind_record_sha256': records,
        'blind_snapshot_png_sha256': pngs,
        'cases': cases,
        'consensus_sha256': records['1103-consensus-847.json'],
        'decoding': DECODING,
        'decision_sha256': PINNED['decision_sha256'],
        'design_sha256': sha256_file(DESIGN),
        'exclusions': [],
        'labeling_caveat': caveat,
        'manifest_sha256': PINNED['manifest_sha256'],
        'mapping_sha256': PINNED['mapping_sha256'],
        'max_inference_calls': 40,
        'model_calls': 0,
        'model_manifest_sha256': PINNED['model_manifest_sha256'],
        'model_runtime': {
            'arm': 'corrected_4b',
            'decoding': 'greedy',
            'model_manifest': 'docs/experiments/stage-a-qwen-model-v1-manifest.json',
            'runtime_root': str(RUNTIME),
            'source_freeze': 'docs/experiments/stage-a-visible-state-local-diagnostic-freeze-v1.json',
        },
        'permutation_sha256': sha256_file(PRIVATE / 'permutation.json'),
        'primary_set': [case['opaque_id'] for case in cases if case['kind'] == 'main'],
        'prompt_sha256': PINNED['prompt_sha256'],
        'purpose': 'diagnostic_only',
        'retries': 0,
        'run_order': {
            'algorithm': (
                'random.Random(seed).shuffle of opaque ids c01..c40 in ascending '
                'order. Stratum S is inside that shuffle and flagged '
                'in_h1_h3_decision false.'
            ),
            'order': order,
            'seed': run_order_seed,
        },
        'runtime_manifest': runtime,
        'schema_sha256': PINNED['schema_sha256'],
        'schema_version': 'aegis360.factorial-heldout-freeze.v1',
        'secondary_fields': {
            'gating': False,
            'names': ['transition_support', 'viewpoint_change'],
            'policy': (
                'viewpoint_change and transition_support are scored separately '
                'and are not gating.'
            ),
        },
        'stage-a-factorial-heldout-freeze-v1': {
            'case_count': 40,
            'exclusions': 0,
            'note': (
                'Hash seal before any model call. Blind foreground and setting '
                'labels matched construction on every case. Stratum S is '
                'exploratory and outside the H1-H3 decision.'
            ),
            'primary_n': 32,
            'status': 'frozen_unrun',
            'stratum_s_n': 8,
        },
        'status': 'frozen_unrun',
        'stops': {
            'host_swap_rise_bytes': 5368709120,
            'max_inference_calls': 40,
            'retries': 0,
            'root_free_minimum_bytes': 10 * GIB,
            'sampled_rss_bytes': 8589934592,
            'thermal': ['serious', 'critical'],
            'wall_seconds': 120,
        },
        'stratum_s': [case['opaque_id'] for case in cases if case['kind'] == 'stratum_s'],
        'thresholds_sha256': PINNED['thresholds_sha256'],
        'thresholds_source': (
            'docs/experiments/stage-a-visible-state-freeze-v1.json author vectors. '
            'The visible-state diagnostic freezes pin this file in source_sha256. '
            'There is no separate thresholds file.'
        ),
    }


def snapshot_inventory(snapshot_dir: Path) -> list[Path]:
    files = [path for path in snapshot_dir.rglob('*') if path.is_file()]
    dirs = [path for path in snapshot_dir.rglob('*') if path.is_dir()]
    require(len(files) == 80, f'snapshot file count {len(files)}')
    require(len(dirs) == 40, f'snapshot dir count {len(dirs)}')
    allowed_dirs = {f'c{index:02d}' for index in range(1, 41)}
    require({path.name for path in dirs} == allowed_dirs, 'snapshot directories')
    for path in files:
        rel = path.relative_to(snapshot_dir).as_posix()
        require(rel.endswith('/early.png') or rel.endswith('/late.png'), rel)
        require(path.suffix == '.png', rel)
    require(not any(path.suffix != '.png' for path in files), 'non-png in snapshot')
    return files


def verify(freeze_path: Path = FREEZE_PATH, *, snapshot_dir: Path | None = None,
           mapping_path: Path | None = None) -> dict:
    """Recompute every pinned hash. Raises FreezeError on the first mismatch."""
    raw = freeze_path.read_bytes()
    seal_path = freeze_path.with_suffix('.sha256')
    require(seal_path.read_text() == hashlib.sha256(raw).hexdigest() + '\n',
            'seal does not match the freeze bytes')
    document = json.loads(raw)
    require(document['status'] == 'frozen_unrun', 'status')
    require(document['purpose'] == 'diagnostic_only', 'purpose')
    require(document['acceptance_authority'] is False, 'acceptance_authority')
    require(document['model_calls'] == 0, 'model_calls')
    require(document['retries'] == 0, 'retries')
    require(document['max_inference_calls'] == 40, 'max calls')
    require(document['exclusions'] == [], 'exclusions')
    require(document['decoding'] == DECODING, 'decoding')
    stops = document['stops']
    require(stops['wall_seconds'] == 120, 'wall')
    require(stops['sampled_rss_bytes'] == 8589934592, 'rss')
    require(stops['host_swap_rise_bytes'] == 5368709120, 'swap rise')
    require(stops['thermal'] == ['serious', 'critical'], 'thermal')
    require(stops['root_free_minimum_bytes'] == 10 * GIB, 'root free')
    require(stops['max_inference_calls'] == 40 and stops['retries'] == 0, 'call budget')
    require(document['secondary_fields']['gating'] is False, 'secondary gating')
    section = document['stage-a-factorial-heldout-freeze-v1']
    require(section['status'] == 'frozen_unrun', 'section status')
    require(section['primary_n'] == 32 and section['stratum_s_n'] == 8, 'section counts')
    for key, path in (
        ('prompt_sha256', PROMPT),
        ('schema_sha256', SCHEMA),
        ('binder_sha256', BINDER),
        ('thresholds_sha256', THRESHOLDS),
        ('decision_sha256', ADR),
        ('design_sha256', DESIGN),
        ('model_manifest_sha256', MODEL_MANIFEST),
    ):
        require(document[key] == PINNED.get(key, document[key]), f'{key} pin')
        require(sha256_file(path) == document[key], f'{key} disk')
    mapping = mapping_path or MAPPING
    require(sha256_file(mapping) == document['mapping_sha256'], 'mapping bytes')
    require(document['mapping_sha256'] == PINNED['mapping_sha256'], 'mapping pin')
    if mapping_path is None:
        require(sha256_file(PRIVATE / 'mapping.py') == document['mapping_sha256'],
                'private mapping')
        require((PRIVATE / 'mapping.sha256').read_text().strip()
                == document['mapping_sha256'], 'mapping.sha256')
    require(sha256_file(PRIVATE / 'manifest.json') == document['manifest_sha256'],
            'manifest bytes')
    require(document['manifest_sha256'] == PINNED['manifest_sha256'], 'manifest pin')
    require((PRIVATE / 'manifest.sha256').read_text().strip()
            == document['manifest_sha256'], 'manifest.sha256')
    require(sha256_file(PRIVATE / 'permutation.json') == document['permutation_sha256'],
            'permutation')
    rule = analysis_rule_text()
    require(document['analysis_rule']['text'] == rule, 'analysis rule text')
    require(document['analysis_rule']['sha256'] == sha256_text(rule), 'analysis rule hash')
    fourb = load_json(FOURB_FREEZE)
    require(document['runtime_manifest'] == fourb['runtime_manifest'], 'runtime manifest')
    require(sha256_file(RUNTIME / 'stage-a-qwen-repaired-adapter-v1')
            == PINNED['native_binary_sha256'], 'binary disk')
    require(sha256_file(RUNTIME / 'default.metallib') == PINNED['metallib_sha256'],
            'metallib disk')
    snapshot = snapshot_dir or SNAPSHOT
    files = snapshot_inventory(snapshot)
    found = {}
    for path in files:
        found[path.relative_to(snapshot).as_posix()] = sha256_file(path)
    require(found == document['blind_snapshot_png_sha256'], 'snapshot png hashes')
    manifest = load_json(PRIVATE / 'manifest.json')
    recorded = {
        item['path'].removeprefix('blind-snapshot/'): item['sha256']
        for item in manifest['files'] if item['path'].startswith('blind-snapshot/')
    }
    require(recorded == document['blind_snapshot_png_sha256'], 'manifest png hashes')
    records = {
        path.name: sha256_file(path) for path in sorted(RECORDS.iterdir()) if path.is_file()
    }
    require(records == document['blind_record_sha256'], 'blind record hashes')
    require(document['consensus_sha256'] == records['1103-consensus-847.json'],
            'consensus hash')
    consensus = load_json(RECORDS / '1103-consensus-847.json')
    require(document['labeling_caveat'] == labeling_caveat(consensus), 'caveat')
    permutation = load_json(PRIVATE / 'permutation.json')['opaque_to_internal']
    require(len(document['cases']) == 40, 'case count')
    require(len(document['primary_set']) == 32, 'primary set')
    require(len(document['stratum_s']) == 8, 'stratum set')
    require(set(document['primary_set']).isdisjoint(document['stratum_s']), 'overlap')
    for case in document['cases']:
        require(case['internal_id'] == permutation[case['opaque_id']], case['opaque_id'])
        params = load_json(PRIVATE / 'cases' / case['internal_id'] / 'params.json')
        truth = params['expected_truth']
        require(case['expected_class'] == truth['expected_class'], case['opaque_id'])
        require(case['expected_fields'] == truth['raw_observation'], case['opaque_id'])
        require(case['cell'] == params['cell'], case['opaque_id'])
        require(case['kind'] == params['case_kind'], case['opaque_id'])
        require(case['in_h1_h3_decision'] is (case['kind'] == 'main'), case['opaque_id'])
        row = consensus[case['opaque_id']]
        require(row['consensus'] is True, case['opaque_id'])
        require(row['truth']['fg'] == case['expected_fields']['foreground_rearrangement'],
                case['opaque_id'])
        require(row['truth']['setting'] == case['expected_fields']['setting_relation'],
                case['opaque_id'])
    require([case['opaque_id'] for case in document['cases'] if case['kind'] == 'main']
            == document['primary_set'], 'primary order')
    require([case['opaque_id'] for case in document['cases'] if case['kind'] == 'stratum_s']
            == document['stratum_s'], 'stratum order')
    run_order = document['run_order']
    require(type(run_order['seed']) is int, 'run-order seed type')
    expected_order = shuffled_ids(run_order['seed'])
    require([item['opaque_id'] for item in run_order['order']] == expected_order,
            'run order')
    require(len(run_order['order']) == 40, 'run order length')
    require(len({item['opaque_id'] for item in run_order['order']}) == 40, 'run order unique')
    by_opaque = {case['opaque_id']: case for case in document['cases']}
    for item in run_order['order']:
        case = by_opaque[item['opaque_id']]
        require(item['kind'] == case['kind'], item['opaque_id'])
        require(item['in_h1_h3_decision'] is case['in_h1_h3_decision'], item['opaque_id'])
        require(item['internal_id'] == case['internal_id'], item['opaque_id'])
    if freeze_path == FREEZE_PATH:
        require(STAGE_FREEZE.read_bytes() == raw, 'T7 freeze copy')
        require(STAGE_SEAL.read_text() == seal_path.read_text(), 'T7 seal copy')
    return document


def write_freeze(run_order_seed: int) -> str:
    document = build_document(run_order_seed)
    payload = canonical_bytes(document)
    seal = hashlib.sha256(payload).hexdigest() + '\n'
    FREEZE_PATH.write_bytes(payload)
    SEAL_PATH.write_text(seal)
    STAGE_FREEZE.parent.mkdir(parents=True, exist_ok=True)
    STAGE_FREEZE.write_bytes(payload)
    STAGE_SEAL.write_text(seal)
    verify(FREEZE_PATH)
    return seal.strip()


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == '--write':
        print(write_freeze(int(sys.argv[2])))
        return 0
    document = verify(FREEZE_PATH)
    print(json.dumps({
        'status': document['status'],
        'seal_sha256': SEAL_PATH.read_text().strip(),
        'run_order_seed': document['run_order']['seed'],
        'cases': len(document['cases']),
        'exclusions': document['exclusions'],
        'primary': len(document['primary_set']),
        'stratum_s': len(document['stratum_s']),
    }, sort_keys=True))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except FreezeError as error:
        print(f'freeze verification failed: {error}', file=sys.stderr)
        sys.exit(1)

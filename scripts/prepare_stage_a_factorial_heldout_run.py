#!/usr/bin/env python3
"""Build six-image held-out packets. No model load and no inference."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
sys.path.insert(0, str(REPO / 'scripts'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape
from aegis360.sparse_story_media_tree import publish_sanitized_bundle, sanitize_png_bytes
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes
import audit_stage_a_factorial_heldout_run as audit

PROMPT_NAMES = ('prompt.txt', 'raw-observation-schema.json')


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')


def packet_refs(gate):
    refs = [row['media_ref'] for row in gate['index']['packets'][0]['projection']['rows']]
    audit.require(len(refs) == 6 and len(set(refs)) == 6, 'six unique rows required')
    return refs


def assert_packet(destination, early, late, gate):
    """Rows 01-03 are the early PNG and rows 04-06 are the late PNG."""
    refs = packet_refs(gate)
    early_packet = sanitize_png_bytes(early)
    late_packet = sanitize_png_bytes(late)
    raw_expected = [early, early, early, late, late, late]
    bundle_expected = [early_packet, early_packet, early_packet, late_packet, late_packet, late_packet]
    for index, data in enumerate(raw_expected, start=1):
        actual = (destination / 'raw' / f'row-{index:02d}.png').read_bytes()
        audit.require(actual == data, f'raw row {index} mismatch')
    for ref, data in zip(refs, bundle_expected):
        actual = (destination / 'bundle' / ref).read_bytes()
        audit.require(actual == data, 'bundle row mismatch')
    files = {path.relative_to(destination / 'bundle').as_posix()
             for path in (destination / 'bundle').rglob('*') if path.is_file()}
    audit.require(files == set(refs) | {'adapter-index.json'}, 'bundle must be closed')
    return [hashlib.sha256(data).hexdigest() for data in bundle_expected]


def build_packet(destination, early, late, gate, gate_bytes):
    """Publish one case directory. destination must not already exist."""
    destination = Path(destination)
    audit.require(not destination.exists(), 'packet destination exists')
    refs = packet_refs(gate)
    images = [early, early, early, late, late, late]
    payloads = list(zip(refs, images))
    destination.mkdir(mode=0o700)
    raw = destination / 'raw'
    raw.mkdir(mode=0o700)
    for index, data in enumerate(images, start=1):
        path = raw / f'row-{index:02d}.png'
        path.write_bytes(data)
        path.chmod(0o444)
    media = publish_sanitized_bundle(
        index=gate['index'],
        private_packets=gate['private_packets'],
        ordered_private_packet_sha256s=gate['ordered_private_packet_sha256s'],
        salt_hex=gate['salt_hex'],
        payloads=payloads,
        destination=destination / 'bundle')
    private_path = destination / 'private-input.json'
    private_path.write_bytes(gate_bytes)
    private_path.chmod(0o444)
    media_path = destination / 'media-result.json'
    media_path.write_bytes(media)
    media_path.chmod(0o444)
    image_sha256s = assert_packet(destination, early, late, gate)
    return {
        'image_sha256s': image_sha256s,
        'raw_sha256s': [hashlib.sha256(data).hexdigest() for data in images],
        'private_input_sha256': hashlib.sha256(gate_bytes).hexdigest(),
        'media_result_sha256': hashlib.sha256(media).hexdigest(),
    }


def _stage_prompt(stage):
    prompt_root = stage / 'prompt_schema'
    prompt_root.mkdir()
    for name in PROMPT_NAMES:
        dest = prompt_root / name
        dest.write_bytes((REPO / 'prompts/stage-a-visible-state-v1' / name).read_bytes())
        dest.chmod(0o444)
    prompt_root.chmod(0o555)
    manifest = _observe_asset_manifest_shape(root=prompt_root, asset_kind='prompt_schema')
    (stage / 'prompt-manifest.json').write_bytes(canonical_asset_manifest_shape_bytes(manifest))


def prepare(stage=audit.STAGE, freeze_path=audit.FREEZE, snapshot=audit.SNAPSHOT, gate_path=audit.GATE):
    stage = Path(stage)
    audit.require(not stage.exists(), 'held-out run stage exists')
    frozen = audit.load_freeze(freeze_path)
    gate_bytes = Path(gate_path).read_bytes()
    gate = json.loads(gate_bytes)
    by_id = audit.cases_by_id(frozen)
    created = False
    try:
        stage.mkdir(mode=0o700)
        created = True
        _stage_prompt(stage)
        (stage / 'inputs').mkdir(mode=0o700)
        cases = []
        for opaque_id in audit.run_order_ids(frozen):
            case = by_id[opaque_id]
            early_path = Path(snapshot) / opaque_id / 'early.png'
            late_path = Path(snapshot) / opaque_id / 'late.png'
            early = early_path.read_bytes()
            late = late_path.read_bytes()
            early_hash = hashlib.sha256(early).hexdigest()
            late_hash = hashlib.sha256(late).hexdigest()
            audit.require(early_hash == frozen['blind_snapshot_png_sha256'][f'{opaque_id}/early.png'],
                          'early hash mismatch ' + opaque_id)
            audit.require(late_hash == frozen['blind_snapshot_png_sha256'][f'{opaque_id}/late.png'],
                          'late hash mismatch ' + opaque_id)
            built = build_packet(stage / 'inputs' / opaque_id, early, late, gate, gate_bytes)
            cases.append({
                'cell': case['cell'],
                'expected_class': case['expected_class'],
                'expected_fields': case['expected_fields'],
                'image_sha256s': built['image_sha256s'],
                'in_h1_h3_decision': case['in_h1_h3_decision'],
                'internal_id': case['internal_id'],
                'kind': case['kind'],
                'media_result_sha256': built['media_result_sha256'],
                'opaque_id': opaque_id,
                'private_input_sha256': built['private_input_sha256'],
                'raw_sha256s': built['raw_sha256s'],
                'source_early_sha256': early_hash,
                'source_late_sha256': late_hash,
            })
        probe_case = audit.run_order_ids(frozen)[0]
        manifest = {
            'acceptance_authority': False,
            'cases': cases,
            'freeze_sha256': audit.SEAL,
            'inference_started': False,
            'model_calls': 0,
            'probe_case': probe_case,
            'purpose': 'diagnostic_only',
            'schema_version': 'aegis360.factorial-heldout-run.v1',
        }
        manifest_path = stage / 'manifest.json'
        write_json(manifest_path, manifest)
        manifest_path.chmod(0o444)
        (stage / 'freeze.sha256').write_text(audit.SEAL + '\n')
        return manifest
    except BaseException:
        if created and stage.exists():
            shutil.rmtree(stage)
        raise


def main():
    manifest = prepare()
    print(json.dumps({'state': 'prepared', 'inference_started': False, 'model_calls': 0,
                      'cases': len(manifest['cases']), 'probe_case': manifest['probe_case']},
                     sort_keys=True))


if __name__ == '__main__':
    main()

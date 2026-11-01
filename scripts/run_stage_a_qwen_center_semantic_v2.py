#!/usr/bin/env python3
"""One-shot bounded, closed-tree Qwen two-image synthetic sensitivity gate."""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import validate_asset_tree  # noqa: E402
from aegis360.sparse_story_semantics import validate_raw_observation, derive_event_class  # noqa: E402
from aegis360.sparse_story_runner_contract import (  # noqa: E402
    canonical_adapter_request_shape_bytes, validate_adapter_request_shape,
)
from run_stage_a_choice_trace import swap_bytes, thermal, stop_owned  # noqa: E402


ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-qwen-center-semantic-results-v2'
BUILD = ROOT / 'build/stage-a-qwen-pair-adapter-v2'
BINARY_NAME = 'stage-a-qwen-pair-adapter-v2'
SOURCE_FILE = 'StageAQwenPairAdapterV2Main.swift'
MODEL = ROOT / 'build/stage-a-qwen-model-runtime-v1'
PROMPT = ROOT / 'build/stage-a-qwen-center-semantic-prompt-v2'
MODEL_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-model-v1-manifest.json'
PROMPT_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-center-semantic-v2-manifest.json'
SOURCES = {'static': 'stage-a-guided-sensitivity-static-v1',
           'palette_step': 'stage-a-guided-sensitivity-palette-v1'}
METALLIB_SHA = '8f042bff23726e999c5f1a37a9acf454b057d7f42a4a7dbefd22d5a2b133ba59'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def checked_tree(path: Path, manifest_path: Path, kind: str) -> str:
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    if manifest['asset_kind'] != kind:
        raise SystemExit('asset kind changed')
    proof = validate_asset_tree(manifest=manifest, root=path)
    proof.close()
    return hashlib.sha256(raw).hexdigest()


def sandbox_policy(output: Path) -> str:
    return ('(version 1)(allow default)(deny network*)'
            '(deny file-write*)'
            f'(allow file-write* (subpath "{output}"))')


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in SOURCES:
        raise SystemExit('usage: run_stage_a_qwen_palette_pair.py static|palette_step')
    variant = sys.argv[1]
    output = STAGE / variant
    if output.exists():
        raise SystemExit('one-shot output exists; inspect before retry')
    if variant == 'palette_step':
        previous = STAGE / 'static/result.json'
        if not previous.is_file() or json.loads(previous.read_text())['state'] == 'operational_fail':
            raise SystemExit('static operational gate has not passed')
    source = ROOT / 'build' / SOURCES[variant]
    prior = json.loads((source / 'result.json').read_text())
    if prior['state'] != 'pass':
        raise SystemExit('synthetic source not verified')
    model_hash = checked_tree(MODEL, MODEL_MANIFEST, 'model')
    prompt_hash = checked_tree(PROMPT, PROMPT_MANIFEST, 'prompt_schema')
    status = json.loads((BUILD / 'status.json').read_text())
    binary = BUILD / 'runtime' / BINARY_NAME
    if (status['state'] != 'success' or sha(binary) != status['binary_sha256']
            or sha(BUILD / 'runtime/default.metallib') != METALLIB_SHA
            or sha(REPO / 'tools/stage_a_vlm' / SOURCE_FILE) !=
            status['source_sha256'][SOURCE_FILE]):
        raise SystemExit('runtime/source hash changed')
    request = json.loads((source / 'request.json').read_text())
    images = [sha(source / 'bundle' / row['path']) for row in request['media']]
    if images != prior['image_sha256s']:
        raise SystemExit('input image hash changed')
    request['model'].update(root_path=str(MODEL), manifest_sha256=model_hash)
    request['prompt_schema'].update(root_path=str(PROMPT), manifest_sha256=prompt_hash)
    validate_adapter_request_shape(request)
    payload = canonical_adapter_request_shape_bytes(request)
    baseline_swap, baseline_thermal = swap_bytes(), thermal()
    if baseline_thermal in ('serious', 'critical'):
        raise SystemExit('host thermal elevated')
    for name in ('', 'home', 'tmp', 'cache'):
        (output / name).mkdir(parents=True, exist_ok=True)
    (output / 'request.json').write_bytes(payload)
    env = {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin',
           'HOME': str(output / 'home'), 'TMPDIR': str(output / 'tmp') + '/',
           'XDG_CACHE_HOME': str(output / 'cache'),
           'DEVELOPER_DIR': str(ROOT / 'toolchains/xcode-27.2-rc/Xcode.app/Contents/Developer')}
    command = ['/usr/bin/sandbox-exec', '-p', sandbox_policy(output), str(binary)]
    started = time.monotonic()
    peak_swap, peak_thermal, max_rss = baseline_swap, baseline_thermal, 0
    stop_reason = None
    with (output / 'stdout.bin').open('wb') as stdout, (output / 'stderr.bin').open('wb') as stderr:
        process = subprocess.Popen(command, cwd=source / 'bundle', env=env,
                                   stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                                   start_new_session=True)
        assert process.stdin is not None
        process.stdin.write(payload)
        process.stdin.close()
        while process.poll() is None:
            time.sleep(2)
            if time.monotonic() - started > 120:
                stop_reason = 'timeout'
            try:
                peak_swap = max(peak_swap, swap_bytes())
                peak_thermal = max((peak_thermal, thermal()),
                                   key=('nominal', 'fair', 'serious', 'critical').index)
                rss = subprocess.run(['/bin/ps', '-o', 'rss=', '-p', str(process.pid)],
                                     capture_output=True, text=True, timeout=5)
                if rss.returncode == 0:
                    max_rss = max(max_rss, int(rss.stdout.strip()) * 1024)
            except (OSError, ValueError, subprocess.SubprocessError):
                stop_reason = 'monitor_failed'
            if peak_swap - baseline_swap > 5 * 1024**3:
                stop_reason = 'swap_limit'
            if max_rss > 8 * 1024**3:
                stop_reason = 'rss_limit'
            if peak_thermal in ('serious', 'critical'):
                stop_reason = 'thermal_limit'
            if stop_reason:
                stop_owned(process)
                break
        code = process.wait(timeout=5)
    raw = (output / 'stdout.bin').read_bytes()
    observation = None
    error = None
    if code == 0 and not stop_reason and raw and not (output / 'stderr.bin').read_bytes():
        try:
            value = json.loads(raw)
            validate_raw_observation(value)
            observation = value
        except (ValueError, UnicodeDecodeError) as exc:
            error = str(exc)
    metrics_path = output / 'stage-a-guided-metrics.json'
    trace_path = output / 'choice-trace.json'
    operational = observation is not None and metrics_path.is_file() and trace_path.is_file()
    if operational:
        metrics = json.loads(metrics_path.read_text())
        trace = json.loads(trace_path.read_text())
        operational = (all(type(metrics.get(k)) is int and metrics[k] >= 0 for k in
                           ('peak_active_bytes','final_active_bytes','final_cache_bytes'))
                       and isinstance(trace.get('choices'), list))
    event_class = derive_event_class(observation) if operational else None
    if variant == 'static':
        semantic_pass = (event_class == 'no_semantic_change' and
                         observation['early_state_coherence'] == 'observed' and
                         observation['late_state_coherence'] == 'observed' and
                         observation['activity_relation'] == 'same' and
                         observation['setting_relation'] == 'same' and
                         observation['transition_support'] == 'contradicts' and
                         all(observation[field] == 'absent' for field in
                             ('viewpoint_change', 'foreground_rearrangement',
                              'exposure_or_palette_change', 'capture_or_projection_artifact')))
    else:
        semantic_pass = (operational and observation['status'] == 'observed' and
                         observation['activity_relation'] == 'same' and
                         observation['setting_relation'] == 'same' and
                         observation['exposure_or_palette_change'] == 'present' and
                         observation['capture_or_projection_artifact'] == 'absent' and
                         event_class not in ('story_change', 'capture_artifact'))
    result = {'state': ('sensitivity_pass' if semantic_pass
                        else 'semantic_reject' if operational else 'operational_fail'),
              'variant': variant, 'derived_event_class': event_class,
              'observation': observation, 'validation_error': error,
              'exit_code': code, 'stop_reason': stop_reason,
              'elapsed_seconds': round(time.monotonic()-started, 3),
              'peak_sampled_rss_bytes': max_rss, 'swap_rise_bytes': peak_swap-baseline_swap,
              'peak_thermal': peak_thermal, 'model_manifest_sha256': model_hash,
              'prompt_manifest_sha256': prompt_hash,
              'runtime_binary_sha256': status['binary_sha256'],
              'runtime_metallib_sha256': METALLIB_SHA,
              'input_sha256s': images, 'request_sha256': hashlib.sha256(payload).hexdigest(),
              'output_sha256': hashlib.sha256(raw).hexdigest(), 'unexecuted_invocations': 0}
    (output / 'result.json').write_text(json.dumps(result, sort_keys=True, indent=2))
    print(json.dumps(result, sort_keys=True))
    return 0 if result['state'] == 'sensitivity_pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())

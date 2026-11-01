#!/usr/bin/env python3
"""One-shot bounded synthetic checks for the frozen center-focused prompt."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_runner_contract import (  # noqa: E402
    canonical_adapter_request_shape_bytes, validate_adapter_request_shape,
)
from aegis360.sparse_story_semantics import (  # noqa: E402
    _decode_raw, derive_event_class, validate_raw_observation,
)
from run_stage_a_choice_trace import swap_bytes, thermal, stop_owned  # noqa: E402


ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-prompt-v2-sensitivity'
PROMPT = ROOT / 'build/stage-a-prompt-v2'
ADAPTER = ROOT / 'build/stage-a-guided-choice-trace-v1/runtime/stage-a-guided-adapter'
SOURCES = {'static': 'stage-a-guided-sensitivity-static-v1',
           'palette_step': 'stage-a-guided-sensitivity-palette-v1'}
PROMPT_MANIFEST = REPO / 'docs/experiments/stage-a-prompt-v2-manifest.json'
REQUIRE_TRANSITION_CONTRADICTS = False


def parse_validated_observation(raw: bytes) -> tuple[dict | None, str | None, str | None]:
    try:
        candidate = _decode_raw(raw)
        validate_raw_observation(candidate)
        return candidate, derive_event_class(candidate), None
    except ValueError as error:
        return None, None, str(error)


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in SOURCES:
        raise SystemExit('usage: run_stage_a_prompt_v2_sensitivity.py static|palette_step')
    variant = sys.argv[1]
    output = STAGE / variant
    if output.exists():
        raise SystemExit('one-shot run exists; inspect before retry')
    source = ROOT / 'build' / SOURCES[variant]
    prior = json.loads((source / 'result.json').read_text())
    if prior['state'] != 'pass' or not ADAPTER.is_file():
        raise SystemExit('frozen source or adapter unverified')
    request = json.loads((source / 'request.json').read_text())
    manifest = json.loads(PROMPT_MANIFEST.read_text())
    if manifest['asset_kind'] != 'prompt_schema' or not PROMPT.is_dir():
        raise SystemExit('prompt v2 manifest missing')
    request['prompt_schema']['root_path'] = str(PROMPT)
    request['prompt_schema']['manifest_sha256'] = hashlib.sha256(PROMPT_MANIFEST.read_bytes()).hexdigest()
    validate_adapter_request_shape(request)
    payload = canonical_adapter_request_shape_bytes(request)
    images = [hashlib.sha256((source / 'bundle' / row['path']).read_bytes()).hexdigest()
              for row in request['media']]
    if images != prior['image_sha256s']:
        raise SystemExit('synthetic images changed')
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
    command = ['/usr/bin/sandbox-exec', '-p',
               '(version 1)(allow default)(deny network*)', str(ADAPTER)]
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
    event_class = None
    validation_error = None
    if code == 0 and not stop_reason and raw and not (output / 'stderr.bin').read_bytes():
        observation, event_class, validation_error = parse_validated_observation(raw)
    operational = bool(observation and (output / 'choice-trace.json').is_file()
                       and (output / 'stage-a-guided-metrics.json').is_file())
    expected = (observation is not None
                and observation['activity_relation'] == 'same'
                and observation['setting_relation'] == 'same'
                and observation['viewpoint_change'] == 'absent'
                and observation['foreground_rearrangement'] == 'absent'
                and observation['capture_or_projection_artifact'] == 'absent'
                and (not REQUIRE_TRANSITION_CONTRADICTS
                     or observation['transition_support'] == 'contradicts')
                and observation['exposure_or_palette_change'] == (
                    'absent' if variant == 'static' else 'present'))
    result = {'state': 'sensitivity_pass' if operational and expected else
              'semantic_reject' if operational else 'operational_fail',
              'variant': variant, 'observation': observation, 'event_class': event_class,
              'validation_error': validation_error,
              'exit_code': code, 'stop_reason': stop_reason,
              'request_sha256': hashlib.sha256(payload).hexdigest(),
              'output_sha256': hashlib.sha256(raw).hexdigest(),
              'elapsed_seconds': round(time.monotonic() - started, 3),
              'peak_sampled_rss_bytes': max_rss,
              'swap_rise_bytes': peak_swap - baseline_swap,
              'peak_thermal': peak_thermal, 'unexecuted_invocations': 0}
    (output / 'result.json').write_text(json.dumps(result, sort_keys=True, indent=2))
    print(json.dumps(result, sort_keys=True))
    return 0 if result['state'] == 'sensitivity_pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Run only the processor, denying network and safetensors reads."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from types import SimpleNamespace

from run_stage_a_guided_real_smoke_v3 import RuntimeMonitor, swap_bytes, thermal_state

REPO = Path(__file__).resolve().parents[1]
BASE = Path('/Volumes/T7/aegis-360-items/build')
ROOT = BASE / 'stage-a-pixel-parity-v1'
BUILD = BASE / 'stage-a-pixel-parity-adapter-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    status = ROOT / 'status.json'
    if status.exists():
        raise SystemExit('run exists; no automatic retry')
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for name, expected in manifest['source_sha256'].items():
        if sha(REPO / name) != expected:
            raise ValueError('frozen source changed')
    if sha(ROOT / 'spec.json') != manifest['spec_sha256']:
        raise ValueError('spec changed')
    spec = json.loads((ROOT / 'spec.json').read_text())
    request_path = Path(spec['request_path'])
    if sha(request_path) != manifest['request_sha256']:
        raise ValueError('request changed')
    request = json.loads(request_path.read_text())
    config = Path(request['model']['root_path']) / 'preprocessor_config.json'
    if sha(config) != manifest['processor_config_sha256']:
        raise ValueError('processor config changed')
    inputs = [Path(spec['bundle_root']) / r['path'] for r in request['media']] + [Path(spec['gray_path'])]
    if [sha(p) for p in inputs] != [r['source_sha256'] for r in manifest['rows']]:
        raise ValueError('input identity changed')
    for row in manifest['rows']:
        if sha(ROOT / row['reference_file']) != row['reference_sha256']:
            raise ValueError('reference changed')
    binary = BUILD / 'runtime/stage-a-pixel-parity-adapter-v1'
    built = json.loads((BUILD / 'status.json').read_text())
    if built['state'] != 'success' or sha(binary) != built['binary_sha256']:
        raise ValueError('binary identity changed')
    baseline = swap_bytes()
    thermal = thermal_state()
    if baseline is None or thermal in ('serious', 'critical'):
        raise ValueError('resource precondition failed')
    record = {'state': 'running', 'baseline_swap_bytes': baseline, 'baseline_thermal': thermal,
              'manifest_sha256': sha(ROOT / 'manifest.json'), 'binary_sha256': sha(binary)}
    status.write_text(json.dumps(record, indent=2))
    policy = '(version 1)(allow default)(deny network*)(deny file-read* (regex #".*\\.safetensors$"))'
    (ROOT / 'policy.sb').write_text(policy)
    start = time.monotonic()
    with (ROOT / 'result.json').open('wb') as stdout, (ROOT / 'stderr.log').open('wb') as stderr:
        process = subprocess.Popen(['/usr/bin/sandbox-exec', '-p', policy, str(binary), str(ROOT / 'spec.json')],
                                   stdout=stdout, stderr=stderr, start_new_session=True)
        # This is only the existing resource monitor's process-ownership interface,
        # not a native backend/asset authority proof.
        monitor = RuntimeMonitor(SimpleNamespace(_event=SimpleNamespace(_process=process)), baseline)
        monitor.start()
        try:
            try:
                code = process.wait(timeout=120)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                code = -1
                record['wall_timeout'] = True
        finally:
            monitor.finish()
    record.update(state='completed' if code == 0 and monitor.stop_reason is None else 'invalid',
                  returncode=code, elapsed_seconds=round(time.monotonic()-start, 3),
                  monitor_stop_reason=monitor.stop_reason, peak_swap_bytes=monitor.peak_swap,
                  peak_sampled_rss_bytes=monitor.peak_rss, peak_thermal=monitor.peak_thermal,
                  policy_sha256=sha(ROOT / 'policy.sb'))
    if record['state'] == 'completed':
        result = json.loads((ROOT / 'result.json').read_text())
        if len(result['rows']) != 7 or sum(r['bytes'] for r in result['rows']) > 100*1024*1024:
            raise ValueError('output bound violated')
    status.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))
    return 0 if record['state'] == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())

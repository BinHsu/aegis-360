#!/usr/bin/env python3
"""Run a frozen two-arm, weight-free coefficient diagnostic exactly once."""
import array
import hashlib
import json
import math
from pathlib import Path
import subprocess

from run_stage_a_guided_real_smoke_v3 import RuntimeMonitor, swap_bytes, thermal_state
from types import SimpleNamespace
import time

BASE = Path('/Volumes/T7/aegis-360-items/build')
ROOT = BASE / 'stage-a-bicubic-probe-v1'
FROZEN = BASE / 'stage-a-pixel-parity-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def packed(path):
    """RGBA raster to original Qwen patch ordering, independently of MLX."""
    raster = array.array('f', path.read_bytes())
    if len(raster) != 960 * 544 * 4:
        raise ValueError('unexpected raster size')
    values = array.array('f')
    for by in range(17):
        for bx in range(30):
            for iy in range(2):
                for ix in range(2):
                    for c in range(3):
                        patch = [raster[(((by*2+iy)*16+dy)*960+(bx*2+ix)*16+dx)*4+c]
                                 for dy in range(16) for dx in range(16)]
                        values.extend(patch)
                        values.extend(patch)
    return values


def metrics(a, b):
    if len(a) != 3133440 or len(b) != len(a):
        raise ValueError('unexpected tensor length')
    errors = sorted(abs(x-y) for x, y in zip(a, b))
    if not all(math.isfinite(x) for x in errors):
        raise ValueError('nonfinite tensor')
    return {'mae': sum(errors)/len(errors), 'p99': errors[math.ceil(.99*len(errors))-1],
            'max': errors[-1]}


def main():
    if (ROOT / 'freeze.json').exists():
        raise SystemExit('occupied run; inspect retained evidence, do not rerun')
    spec = json.loads((FROZEN / 'spec.json').read_text())
    request = json.loads(Path(spec['request_path']).read_text())
    manifest = json.loads((FROZEN / 'manifest.json').read_text())
    frame = Path(spec['bundle_root']) / request['media'][0]['path']
    gray = Path(spec['gray_path'])
    inputs = [frame, gray]
    rows = [manifest['rows'][0], manifest['rows'][6]]
    for path, row in zip(inputs, rows):
        if sha(path) != row['source_sha256'] or sha(FROZEN / row['reference_file']) != row['reference_sha256']:
            raise ValueError('frozen identity changed')
    baseline = swap_bytes()
    if baseline is None or thermal_state() in ('serious', 'critical'):
        raise ValueError('resource precondition failed')
    binary = ROOT / 'probe'
    freeze = {'binary_sha256': sha(binary), 'inputs_sha256': [sha(p) for p in inputs],
              'criteria': {'default_native_max': 1e-6, 'gray_arm_max': .0001,
                           'pillow_mae': .005, 'pillow_p99': .03},
              'scope': 'frame A and gray only; production tone curve retained; no weights',
              'source_sha256': sha(Path(__file__).parents[1] / 'tools/stage_a_vlm/StageABicubicProbe.swift')}
    (ROOT / 'freeze.json').write_text(json.dumps(freeze, indent=2)+'\n')
    policy = '(version 1)(allow default)(deny network*)(deny file-read* (regex #".*\\.safetensors$"))'
    start = time.monotonic()
    with (ROOT / 'native.json').open('wb') as out, (ROOT / 'stderr.log').open('wb') as err:
        process = subprocess.Popen(['/usr/bin/sandbox-exec', '-p', policy, str(binary), str(frame), str(gray), str(ROOT)], stdout=out, stderr=err, start_new_session=True)
        monitor = RuntimeMonitor(SimpleNamespace(_event=SimpleNamespace(_process=process)), baseline)
        monitor.start()
        try:
            code = process.wait(timeout=120)
        except subprocess.TimeoutExpired:
            process.kill()
            code = process.wait()
        finally:
            monitor.finish()
    status = {'returncode': code, 'elapsed_seconds': time.monotonic()-start,
              'monitor_stop': monitor.stop_reason, 'peak_rss': monitor.peak_rss,
              'baseline_swap': baseline, 'peak_swap': monitor.peak_swap,
              'thermal': monitor.peak_thermal}
    (ROOT / 'status.json').write_text(json.dumps(status, indent=2)+'\n')
    if code or monitor.stop_reason:
        raise SystemExit('probe invalid; inspect status')
    result = {}
    for name, row, number in zip(['frame', 'gray'], rows, [1, 7]):
        reference = array.array('f', (FROZEN / row['reference_file']).read_bytes())
        native = array.array('f', (FROZEN / f'native/row-{number:02d}.f32').read_bytes())
        default = packed(ROOT / f'{name}-default.rgba32f')
        pillow = packed(ROOT / f'{name}-pillow.rgba32f')
        result[name] = {'default_native': metrics(default, native),
                        'default_reference': metrics(default, reference),
                        'pillow_reference': metrics(pillow, reference),
                        'between_arms': metrics(default, pillow)}
    result['clean_comparison'] = all(result[n]['default_native']['max'] <= 1e-6 for n in ['frame', 'gray']) and result['gray']['between_arms']['max'] <= .0001
    result['coefficient_sufficient'] = result['clean_comparison'] and result['frame']['pillow_reference']['mae'] <= .005 and result['frame']['pillow_reference']['p99'] <= .03
    (ROOT / 'audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()

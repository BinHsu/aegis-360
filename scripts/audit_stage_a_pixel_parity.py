#!/usr/bin/env python3
"""Compare actual float32 processor tensors with the precommitted reference."""
import array
import hashlib
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-pixel-parity-v1')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_values(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('tensor hash mismatch')
    values = array.array('f')
    values.frombytes(raw)
    if len(values) != 2040*1536 or not all(math.isfinite(v) for v in values):
        raise ValueError('tensor shape or values invalid')
    return values


def validate_receipt(manifest, status, result, manifest_digest):
    if (status['state'] != 'completed' or status.get('returncode') != 0
            or status.get('monitor_stop_reason') is not None
            or status.get('wall_timeout', False)
            or manifest_digest != status['manifest_sha256']):
        raise ValueError('native execution or freeze invalid')
    if (len(result['rows']) != 7 or len(manifest['rows']) != 7
            or [r['index'] for r in result['rows']] != list(range(1, 8))
            or [r['index'] for r in manifest['rows']] != list(range(1, 8))
            or [r['calibration'] for r in manifest['rows']] != [False]*6+[True]
            or manifest['shape_per_image'] != [2040, 1536]
            or manifest['grid_per_image'] != [1, 34, 60]):
        raise ValueError('missing or changed tensor rows')


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    status = json.loads((ROOT / 'status.json').read_text())
    result = json.loads((ROOT / 'result.json').read_text())
    validate_receipt(manifest, status, result, sha(ROOT / 'manifest.json'))
    criteria = manifest['criteria']
    cache = {}
    rows = []
    for actual, expected in zip(result['rows'], manifest['rows']):
        if actual['index'] != expected['index'] or actual['shape'] != manifest['shape_per_image'] or actual['grid'] != manifest['grid_per_image']:
            raise ValueError('tensor order/shape changed')
        key = (actual['sha256'], expected['reference_sha256'])
        native = read_values(ROOT / 'native' / actual['file'], actual['sha256'])
        reference = read_values(ROOT / expected['reference_file'], expected['reference_sha256'])
        if key not in cache:
            errors = sorted(abs(a-b) for a, b in zip(native, reference))
            cache[key] = {'mean_abs_error': math.fsum(errors)/len(errors),
                          'p99_abs_error': errors[math.ceil(.99*len(errors))-1],
                          'max_abs_error': errors[-1],
                          'native_mean': math.fsum(native)/len(native),
                          'reference_mean': math.fsum(reference)/len(reference),
                          'values_compared': len(native)}
        metrics = cache[key]
        if expected['calibration']:
            gray_error = max(abs(v-criteria['gray_expected']) for v in native)
            passed = gray_error <= criteria['gray_max_abs_error']
            metrics = {**metrics, 'gray_max_error_from_formula': gray_error}
        else:
            passed = (metrics['mean_abs_error'] <= criteria['frame_mean_abs_error']
                      and metrics['p99_abs_error'] <= criteria['frame_p99_abs_error'])
        rows.append({'index': actual['index'], 'calibration': expected['calibration'],
                     'pass': passed, **metrics})
    # A wrong linear-light interpretation of sRGB128 must fail the gray criterion.
    linear128 = ((128/255 + .055)/1.055)**2.4
    wrong_gray = (linear128-.5)/.5
    if abs(wrong_gray-criteria['gray_expected']) <= criteria['gray_max_abs_error']:
        raise ValueError('gray calibration cannot discriminate gamma failure')
    report = {'state': 'pass' if all(r['pass'] for r in rows) else 'reject',
              'manifest_sha256': status['manifest_sha256'], 'criteria': criteria,
              'rows': rows, 'wrong_linear_gray_rejected': True,
              'wrong_linear_gray_expected': wrong_gray,
              'scope': 'Frozen synthetic pixel preprocessing only; no neural, KV-cache or semantic claim.'}
    (ROOT / 'audit.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    (REPO / 'docs/experiments/stage-a-pixel-parity-v1.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report))
    return 0 if report['state'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())

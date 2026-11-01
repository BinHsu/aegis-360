#!/usr/bin/env python3
"""Run one bounded, offline guided-choice trace on a frozen synthetic bundle."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time


ROOT = Path('/Volumes/T7/aegis-360-items')
BUILD = ROOT / 'build/stage-a-guided-choice-trace-v1'
ADAPTER = BUILD / 'runtime/stage-a-guided-adapter'
THERMAL = ROOT / 'build/stage-a-guided-feasibility-v2/thermal-state'
VARIANTS = {
    'static': 'stage-a-guided-sensitivity-static-v1',
    'palette_step': 'stage-a-guided-sensitivity-palette-v1',
}


def swap_bytes() -> int:
    result = subprocess.run(['/usr/sbin/sysctl', '-n', 'vm.swapusage'],
                            capture_output=True, text=True, check=True, timeout=5)
    match = re.search(r'used = ([0-9]+(?:\.[0-9]+)?)M', result.stdout)
    if match is None:
        raise RuntimeError('swap unavailable')
    return round(float(match.group(1)) * 1024 * 1024)


def thermal() -> str:
    value = subprocess.run([str(THERMAL)], capture_output=True, text=True,
                           check=True, timeout=5).stdout.strip()
    if value not in ('nominal', 'fair', 'serious', 'critical'):
        raise RuntimeError('thermal unavailable')
    return value


def stop_owned(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=5)


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in VARIANTS:
        raise SystemExit('usage: run_stage_a_choice_trace.py static|palette_step')
    variant = sys.argv[1]
    source = ROOT / 'build' / VARIANTS[variant]
    output = BUILD / 'runs' / variant
    if output.exists():
        raise SystemExit('trace run already exists; inspect before retry')
    if json.loads((BUILD / 'status.json').read_text())['state'] != 'success':
        raise SystemExit('trace adapter build not verified')
    prior = json.loads((source / 'result.json').read_text())
    if prior['state'] != 'pass' or prior['variant'] != variant:
        raise SystemExit('frozen synthetic source failed')
    request = (source / 'request.json').read_bytes()
    if hashlib.sha256(request).hexdigest() != prior['request_sha256']:
        raise SystemExit('request changed')
    media = json.loads(request)['media']
    images = [hashlib.sha256((source / 'bundle' / row['path']).read_bytes()).hexdigest()
              for row in media]
    if images != prior['image_sha256s']:
        raise SystemExit('synthetic images changed')
    baseline_swap = swap_bytes()
    baseline_thermal = thermal()
    if baseline_thermal in ('serious', 'critical'):
        raise SystemExit('host thermal elevated')
    for name in ('', 'home', 'tmp', 'cache'):
        (output / name).mkdir(parents=True, exist_ok=True)
    env = {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin',
           'HOME': str(output / 'home'), 'TMPDIR': str(output / 'tmp') + '/',
           'XDG_CACHE_HOME': str(output / 'cache'),
           'DEVELOPER_DIR': str(ROOT / 'toolchains/xcode-27.2-rc/Xcode.app/Contents/Developer')}
    command = ['/usr/bin/sandbox-exec', '-p',
               '(version 1)(allow default)(deny network*)', str(ADAPTER)]
    started = time.monotonic()
    peak_swap, max_rss, peak_thermal = baseline_swap, 0, baseline_thermal
    stop_reason = None
    with (output / 'stdout.bin').open('wb') as stdout, (output / 'stderr.bin').open('wb') as stderr:
        process = subprocess.Popen(command, cwd=source / 'bundle', env=env,
                                   stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                                   start_new_session=True)
        assert process.stdin is not None
        process.stdin.write(request)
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
    trace_path = output / 'choice-trace.json'
    trace = json.loads(trace_path.read_text()) if trace_path.is_file() else None
    same_output = hashlib.sha256(raw).hexdigest() == prior['stdout_sha256']
    valid = (code == 0 and stop_reason is None and same_output
             and not (output / 'stderr.bin').read_bytes()
             and isinstance(trace, dict)
             and trace.get('schema_version') == 'aegis360.stage-a-guided-choice-trace.v1'
             and bool(trace.get('choices')))
    result = {'state': 'pass' if valid else 'fail', 'variant': variant,
              'exit_code': code, 'stop_reason': stop_reason,
              'same_output_as_frozen': same_output,
              'choice_count': len(trace['choices']) if isinstance(trace, dict) else 0,
              'elapsed_seconds': round(time.monotonic() - started, 3),
              'peak_sampled_rss_bytes': max_rss,
              'swap_rise_bytes': peak_swap - baseline_swap,
              'peak_thermal': peak_thermal,
              'unexecuted_invocations': 0}
    (output / 'result.json').write_text(json.dumps(result, sort_keys=True, indent=2))
    print(json.dumps(result, sort_keys=True))
    return 0 if valid else 1


if __name__ == '__main__':
    raise SystemExit(main())

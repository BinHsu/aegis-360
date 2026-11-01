#!/usr/bin/env python3
"""One-shot bounded offline load check for the pinned Qwen3-VL snapshot."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import time

from run_stage_a_choice_trace import swap_bytes, thermal, stop_owned


ROOT = Path('/Volumes/T7/aegis-360-items')
MODEL = ROOT / 'models/qwen3-vl-4b-instruct-mlx-4bit'
STAGE = ROOT / 'build/stage-a-qwen-load-probe-v2'
OUTPUT = STAGE / 'load-run'
BINARY = STAGE / 'runtime/stage-a-qwen-load-probe'


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit('load run exists; inspect before retry')
    if json.loads((STAGE / 'status.json').read_text())['state'] != 'success':
        raise SystemExit('build not verified')
    if not (MODEL / 'acquisition-progress.json').is_file():
        raise SystemExit('model acquisition progress missing')
    baseline_swap, baseline_thermal = swap_bytes(), thermal()
    if baseline_thermal in ('serious', 'critical'):
        raise SystemExit('host thermal elevated')
    for name in ('', 'home', 'tmp', 'cache'):
        (OUTPUT / name).mkdir(parents=True, exist_ok=True)
    env = {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin',
           'HOME': str(OUTPUT / 'home'), 'TMPDIR': str(OUTPUT / 'tmp') + '/',
           'XDG_CACHE_HOME': str(OUTPUT / 'cache'),
           'DEVELOPER_DIR': str(ROOT / 'toolchains/xcode-27.2-rc/Xcode.app/Contents/Developer')}
    cmd = ['/usr/bin/sandbox-exec', '-p', '(version 1)(allow default)(deny network*)',
           str(BINARY), str(MODEL)]
    started = time.monotonic()
    peak_swap, peak_thermal, max_rss = baseline_swap, baseline_thermal, 0
    stop_reason = None
    with (OUTPUT / 'stdout.bin').open('wb') as stdout, (OUTPUT / 'stderr.bin').open('wb') as stderr:
        process = subprocess.Popen(cmd, cwd=MODEL, env=env, stdout=stdout, stderr=stderr,
                                   start_new_session=True)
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
    success = (code == 0 and stop_reason is None
               and (OUTPUT / 'stdout.bin').read_bytes() == b'local_qwen_model_load_pass\n'
               and not (OUTPUT / 'stderr.bin').read_bytes())
    result = {'state': 'load_pass' if success else 'load_fail', 'exit_code': code,
              'stop_reason': stop_reason, 'elapsed_seconds': round(time.monotonic()-started, 3),
              'peak_sampled_rss_bytes': max_rss, 'swap_rise_bytes': peak_swap-baseline_swap,
              'peak_thermal': peak_thermal}
    (OUTPUT / 'result.json').write_text(json.dumps(result, sort_keys=True, indent=2))
    print(json.dumps(result, sort_keys=True))
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())

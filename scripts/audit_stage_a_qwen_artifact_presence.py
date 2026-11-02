#!/usr/bin/env python3
"""Independently rehash and score all frozen artifact-presence diagnostics."""

import hashlib
import json
from pathlib import Path


ROOT = Path('/Volumes/T7/aegis-360-items/build')
REPO = Path(__file__).resolve().parents[1]
PROMPT_MANIFEST = REPO / 'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'
ARMS = [(ROOT / 'stage-a-qwen-artifact-presence-synthetic-v1' / name, expected)
        for name, expected in (('static', 'absent'), ('palette_step', 'absent'),
                               ('scene_step', 'absent'), ('artifact_step', 'present'))]
ARMS += [(ROOT / 'stage-a-qwen-artifact-presence-real-v1/artifact_step', 'present')]
ARMS += [(ROOT / 'stage-a-qwen-artifact-presence-real-negatives-v1' /
          f'case-{i:02d}', 'absent') for i in range(1, 7)]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    manifest_hash = sha(PROMPT_MANIFEST)
    records = []
    for path, expected in ARMS:
        result = json.loads((path / 'result.json').read_text())
        raw = (path / 'stdout.bin').read_bytes()
        metrics = json.loads((path / 'stage-a-guided-metrics.json').read_text())
        trace = json.loads((path / 'choice-trace.json').read_text())
        if (result['state'] != 'sensitivity_pass' or result['exit_code'] != 0
                or result['stop_reason'] is not None or result['unexecuted_invocations'] != 0
                or result['observation'] != {'capture_artifact': expected}
                or json.loads(raw) != {'capture_artifact': expected}
                or sha(path / 'stdout.bin') != result['output_sha256']
                or result['prompt_manifest_sha256'] != manifest_hash
                or not isinstance(trace['choices'], list)
                or not all(type(metrics.get(k)) is int and metrics[k] >= 0 for k in
                           ('peak_active_bytes', 'final_active_bytes', 'final_cache_bytes'))):
            raise SystemExit(f'audit failed: {path.name}')
        records.append({'name': path.name, 'expected': expected,
                        'output_sha256': result['output_sha256'],
                        'elapsed_seconds': result['elapsed_seconds'],
                        'peak_sampled_rss_bytes': result['peak_sampled_rss_bytes'],
                        'swap_rise_bytes': result['swap_rise_bytes'],
                        'trace_choice_count': len(trace['choices'])})
    payload = json.dumps(records, sort_keys=True, separators=(',', ':')).encode()
    print(json.dumps({'arms': len(records),
                      'max_sampled_rss_bytes': max(r['peak_sampled_rss_bytes'] for r in records),
                      'max_swap_rise_bytes': max(r['swap_rise_bytes'] for r in records),
                      'aggregate_sha256': hashlib.sha256(payload).hexdigest(),
                      'records': records}, sort_keys=True))


if __name__ == '__main__':
    main()

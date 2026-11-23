#!/usr/bin/env python3
"""Bounded offline tokenizer/grammar replay; no model weights are loaded."""
import hashlib
import json
from pathlib import Path
import subprocess
import time

REPO = Path(__file__).resolve().parents[1]
BUILD = Path('/Volumes/T7/aegis-360-items/build/stage-a-grammar-fastforward-v1')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence = BUILD / 'evidence-v2'
    status = evidence / 'status.json'
    if status.exists():
        raise SystemExit('replay exists; no automatic retry')
    built = json.loads((BUILD / 'status.json').read_text())
    binary = BUILD / 'runtime/stage-a-grammar-fastforward-v1'
    if built['state'] != 'success' or digest(binary) != built['binary_sha256']:
        raise ValueError('build identity mismatch')
    for name, sha in built['source_sha256'].items():
        source = REPO / ('tools/stage_a_vlm' if name.endswith('.swift') else 'tools') / name
        if digest(source) != sha:
            raise ValueError('source changed')
    schema = REPO / 'prompts/sparse-story-stage-a-v1/raw-observation-schema.json'
    model = BUILD.parent / 'stage-a-qwen8b-model-runtime-v1'
    record = {'state': 'running', 'binary_sha256': digest(binary),
              'schema_sha256': digest(schema), 'cases_sha256': digest(evidence / 'cases.json'),
              'deadline_seconds': 300, 'scope': 'model-free offline grammar replay'}
    status.write_text(json.dumps(record, indent=2))
    start = time.monotonic()
    try:
        with (evidence / 'result.json').open('wb') as stdout, (evidence / 'stderr.log').open('wb') as stderr:
            result = subprocess.run(['/usr/bin/sandbox-exec', '-p', '(version 1)(allow default)(deny network*)',
                                     str(binary), str(model), str(schema), str(evidence / 'cases.json')],
                                    stdout=stdout, stderr=stderr, timeout=300)
        record.update(state='completed' if result.returncode == 0 else 'failed', returncode=result.returncode)
    except subprocess.TimeoutExpired:
        record.update(state='timeout')
    finally:
        record['elapsed_seconds'] = round(time.monotonic() - start, 3)
        status.write_text(json.dumps(record, indent=2) + '\n')
        print(json.dumps(record))
    return 0 if record['state'] == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())

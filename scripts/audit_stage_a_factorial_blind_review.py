#!/usr/bin/env python3
"""Audit the single authorized blind response against predeclared vectors."""
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'src'))
from aegis360.sparse_story_semantics import validate_raw_observation, derive_event_class

FREEZE_SHA = '87bd835016fe83e74bcddbb27ffc2cbe13aecd8784b293d8f71aaf78d01a6ac3'
REQUEST_SHA = '1cd972671165d5c5977f5789b8e8064354d980b3ce33fa6ea644c9f1a2f82f92'
MODEL = 'grok-4.7[context=256k,reasoning_effort=high,fast=true]'


def closed(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def compare(text, vectors):
    observations = json.loads(text, object_pairs_hook=closed)
    if type(observations) is not dict or set(observations) != set('ABCD'):
        raise ValueError('missing/extra case')
    cases = {}
    for case in 'ABCD':
        raw = observations[case]
        validate_raw_observation(raw)
        expected = vectors[case]
        mismatches = {key: {'expected':value, 'observed':raw[key]}
                      for key,value in expected['expected_fields'].items() if raw[key] != value}
        observed_class = derive_event_class(raw)
        cases[case] = dict(raw=raw, field_mismatches=mismatches,
            observed_class=observed_class, expected_class=expected['expected_class'],
            state='pass' if not mismatches and observed_class == expected['expected_class'] else 'reject')
    return dict(state='pass' if all(c['state']=='pass' for c in cases.values()) else 'reject',cases=cases)


def main():
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    freeze = REPO/'docs/experiments/stage-a-foreground-factorial-freeze-v1.json'
    if sha(freeze) != FREEZE_SHA:
        raise ValueError('author vectors changed')
    snapshot = REPO/'.task-ledger/stage-a-factorial-blind-v1'
    manifest = json.loads((snapshot/'manifest.json').read_text())
    canonical = json.dumps(manifest['request'],sort_keys=True,separators=(',',':')).encode()
    if hashlib.sha256(canonical).hexdigest() != REQUEST_SHA or manifest['request_sha256'] != REQUEST_SHA:
        raise ValueError('request changed')
    for image in manifest['request']['images']:
        path = Path(image['path'])
        if sha(path) != image['sha256'] or path.stat().st_size != image['bytes']:
            raise ValueError('image snapshot changed')
    result_path = snapshot/'run/result.json'
    result = json.loads(result_path.read_text())
    if (result['state'] != 'complete' or result['tool_seen'] is not False
            or result['model'] != MODEL or result['request_sha256'] != REQUEST_SHA):
        raise ValueError('review route/completion invalid')
    report = compare(result['response_text'],json.loads(freeze.read_text())['author_vectors'])
    report.update(request_sha256=REQUEST_SHA,freeze_sha256=FREEZE_SHA,
        review_result_sha256=sha(result_path),elapsed_seconds=result['elapsed_seconds'],
        local_model_calls=0,scope='Blind foreground/setting diagnostic only; not Stage A acceptance')
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__ == '__main__':
    main()

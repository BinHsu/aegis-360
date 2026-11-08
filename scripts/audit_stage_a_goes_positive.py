#!/usr/bin/env python3
"""Audit frozen GOES-S search and real-positive Qwen observations."""
import hashlib
import json
import os
from pathlib import Path


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value

ROOT = Path('/Volumes/T7/aegis-360-items')
SEARCH = ROOT / 'build/stage-a-goes-fresh-semantic-v1'
RESULTS = ROOT / 'build/stage-a-qwen-goes-positive-results-v1'
SOURCE = ROOT / 'media/stage-a-goes-fresh-semantic-v1/goes-original.webm'
SOURCE_SHA = '7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da'
CENTERS = {'case-02': 56.0, 'case-03': 80.9}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def need(ok, message):
    if not ok:
        raise SystemExit(message)


def main():
    need(sha(SOURCE) == SOURCE_SHA, 'source SHA')
    key = json.loads((SEARCH / 'hidden-key.json').read_text())
    need(key['source_sha256'] == SOURCE_SHA, 'key source')
    need({x['case_id']: x['timestamp_seconds'] for x in key['selected']} ==
         {'case-01': 6.6, **CENTERS}, 'frozen centers')
    assessment = json.loads((SEARCH / 'local-assessment.json').read_text())
    need({k: x['status'] for k, x in assessment['labels'].items()} ==
         {'case-01': 'unassessable', 'case-02': 'changed', 'case-03': 'changed'},
         'local labels')
    snap = json.loads((SEARCH / 'snapshot-manifest.json').read_text())
    need(len(snap['files']) == 12 and snap['source_sha256'] == SOURCE_SHA, 'snapshot count')
    for entry in snap['files']:
        p = SEARCH / 'snapshot' / entry['name']
        need(p.stat().st_size == entry['bytes'] and sha(p) == entry['sha256'], 'snapshot image')
    summary = {}
    for case in CENTERS:
        manifest = json.loads((SEARCH / f'{case}-grok-manifest.json').read_text())
        req = manifest['request']
        canonical = json.dumps(req, sort_keys=True, separators=(',', ':')).encode()
        need(hashlib.sha256(canonical).hexdigest() == manifest['request_sha256'], 'Grok request hash')
        need(req['model'] == 'grok-4.7[context=256k,reasoning_effort=high,fast=true]' and
             req['account'] == review_account() and len(req['images']) == 4,
             'Grok route')
        for entry in req['images']:
            p = Path(entry['path'])
            need(p.stat().st_size == entry['bytes'] and sha(p) == entry['sha256'], 'Grok image')
        grok = json.loads((SEARCH / f'{case}-grok-run-v1/result.json').read_text())
        need(grok['state'] == 'complete' and grok['stop_reason'] == 'end_turn' and
             not grok['tool_seen'] and grok['request_sha256'] == manifest['request_sha256']
             and json.loads(grok['response_text'])['status'] == 'changed', 'Grok result')
        source = ROOT / 'build/stage-a-goes-qwen-input-v1' / case
        prior = json.loads((source / 'result.json').read_text())
        request = json.loads((source / 'request.json').read_text())
        need(prior['state'] == 'pass' and prior['source_sha256'] == SOURCE_SHA and
             prior['grok_result_sha256'] == sha(SEARCH / f'{case}-grok-run-v1/result.json'),
             'Qwen source proof')
        images = [sha(source / 'bundle' / row['path']) for row in request['media']]
        need(len(images) == 6 and images == prior['image_sha256s'], 'Qwen images')
        outputs = []
        for serial in ('first', 'repeat'):
            run = RESULTS / serial / case / 'relation'
            result = json.loads((run / 'result.json').read_text())
            raw = (run / 'stdout.bin').read_bytes()
            need(result['state'] == 'observed' and result['observation'] ==
                 {'center_relation': 'changed'} and result['exit_code'] == 0 and
                 result['stop_reason'] is None and result['unexecuted_invocations'] == 0
                 and not result['validation_error'] and result['input_sha256s'] == images
                 and result['output_sha256'] == hashlib.sha256(raw).hexdigest()
                 and json.loads(raw) == {'center_relation': 'changed'}, 'Qwen result')
            need((run / 'choice-trace.json').is_file() and
                 (run / 'stage-a-guided-metrics.json').is_file() and
                 not (run / 'stderr.bin').read_bytes(), 'Qwen proof files')
            outputs.append(raw)
        need(outputs[0] == outputs[1], 'Qwen repeat mismatch')
        summary[case] = {'center_seconds': CENTERS[case], 'grok': 'changed',
                         'qwen_first': 'changed', 'qwen_repeat': 'changed',
                         'output_sha256': hashlib.sha256(outputs[0]).hexdigest()}
    print(json.dumps({'state': 'pass', 'cases': summary,
                      'source_sha256': SOURCE_SHA,
                      'snapshot_manifest_sha256': sha(SEARCH / 'snapshot-manifest.json'),
                      'assessment_sha256': sha(SEARCH / 'local-assessment.json')},
                     sort_keys=True))


if __name__ == '__main__':
    main()

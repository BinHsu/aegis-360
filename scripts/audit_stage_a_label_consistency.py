#!/usr/bin/env python3
"""Validate the five frozen no-tools label diagnostics without asserting truth."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-label-consistency-nov09')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    rows = []
    for i in range(1, 6):
        manifest = json.loads((ROOT / f'manifest-{i}.json').read_text())
        request = manifest['request']
        assert sha(json.dumps(request, sort_keys=True, separators=(',', ':')).encode()) == manifest['request_sha256']
        assert len(request['images']) == 4
        for image in request['images']:
            data = Path(image['path']).read_bytes()
            assert len(data) == image['bytes'] and sha(data) == image['sha256']
        raw = (ROOT / f'review-{i}/result.json').read_bytes()
        result = json.loads(raw)
        assert result['state'] == 'complete' and not result['tool_seen']
        assert result['stop_reason'] == 'end_turn' and result['error'] is None
        assert result['request_sha256'] == manifest['request_sha256']
        response = json.loads(result['response_text'])
        assert response['status'] in ('same', 'changed', 'unclear')
        assert all(k in response for k in ('shared_static_landmarks', 'activity_before', 'activity_after', 'place_before', 'place_after', 'rationale', 'ambiguity'))
        rows.append({'case': i, 'status': response['status'], 'result_sha256': sha(raw)})
    claude = json.loads((ROOT / 'claude-methods/result.json').read_text())
    assert not claude.get('is_error') and 'claude-opus-5-5' in claude['modelUsage']
    print(json.dumps({'state': 'pass', 'completed': len(rows), 'rows': rows}, sort_keys=True))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Audit the five frozen ACP direct-image verdicts and input hashes."""

import hashlib
import json
from pathlib import Path


ROOTS = [
    (Path('/Volumes/T7/aegis-360-items/build/stage-a-cursor-acp-direct-images-v2'),
     {'static': 'refuted', 'changed': 'supported', 'lcs15': 'refuted'}),
    (Path('/Volumes/T7/aegis-360-items/build/stage-a-cursor-acp-real-controls-v1'),
     {'real_negative': 'refuted', 'exposed_real_positive': 'supported'}),
]


def parse_response(raw: str) -> dict:
    text = raw.strip()
    if text.startswith('```json') and text.endswith('```'):
        text = text[7:-3].strip()
    value = json.loads(text)
    if not isinstance(value, dict) or set(value) != {'status', 'visual_evidence', 'uncertainty'}:
        raise ValueError('response schema')
    if value['status'] not in ('supported', 'refuted', 'unassessable'):
        raise ValueError('response status')
    if not all(isinstance(value[k], str) and value[k].strip() for k in value):
        raise ValueError('response fields')
    return value


def main() -> None:
    for root, expected in ROOTS:
        for name, label in expected.items():
            manifest = json.loads((root / f'{name}-manifest.json').read_text())
            request = manifest['request']
            digest = hashlib.sha256(json.dumps(request, sort_keys=True,
                        separators=(',', ':')).encode()).hexdigest()
            if digest != manifest['request_sha256']:
                raise SystemExit(f'{name}: manifest hash mismatch')
            for item in request['images']:
                data = Path(item['path']).read_bytes()
                if len(data) != item['bytes'] or hashlib.sha256(data).hexdigest() != item['sha256']:
                    raise SystemExit(f'{name}: image changed')
            result = json.loads((root / request['run_name'] / 'result.json').read_text())
            if (result['state'] != 'complete' or result['stop_reason'] != 'end_turn' or
                    result['tool_seen'] or result['request_sha256'] != digest):
                raise SystemExit(f'{name}: operational failure')
            verdict = parse_response(result['response_text'])
            if verdict['status'] != label:
                raise SystemExit(f'{name}: expected {label}, got {verdict["status"]}')
            print(name, verdict['status'], digest)


if __name__ == '__main__':
    main()

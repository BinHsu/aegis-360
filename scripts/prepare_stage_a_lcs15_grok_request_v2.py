#!/usr/bin/env python3
"""Freeze a second LCS-15 request after the guarded first attempt."""

import hashlib
import json
from pathlib import Path
import stat


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-lcs15-event-search-v1')
SNAPSHOT = ROOT / 'snapshot'
OLD = ROOT / 'cursor-request-manifest.json'
NEW = ROOT / 'cursor-request-manifest-v2.json'
EXPECTED_OLD = '47666511c5c7fccec8c9a2d3e4673364bdedc5eba5f88f61885b11466c4afae7'


def main() -> None:
    if NEW.exists() or (ROOT / 'cursor-run-v2').exists():
        raise SystemExit('v2 request or run already exists')
    old = json.loads(OLD.read_text())
    if old['request_sha256'] != EXPECTED_OLD:
        raise SystemExit('v1 request changed')
    request = old['request'].copy()
    canonical_old = json.dumps(request, sort_keys=True, separators=(',', ':')).encode()
    if hashlib.sha256(canonical_old).hexdigest() != EXPECTED_OLD:
        raise SystemExit('v1 request hash mismatch')
    if Path(request['workspace']).resolve() != SNAPSHOT:
        raise SystemExit('workspace changed')
    for item in request['files']:
        path = SNAPSHOT / item['name']
        if (path.is_symlink() or not path.is_file() or
                path.stat().st_size != item['bytes'] or
                stat.S_IMODE(path.stat().st_mode) != 0o444 or
                hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']):
            raise SystemExit(f"snapshot file changed: {item['name']}")
    if {item['name'] for item in request['files']} != {p.name for p in SNAPSHOT.iterdir()}:
        raise SystemExit('snapshot file set changed')
    if (SNAPSHOT / 'prompt.txt').read_text() != request['prompt']:
        raise SystemExit('prompt changed')
    request['schema_version'] = 'aegis360.cursor-lcs15-readonly-request.v2'
    request['tool_scope'] = 'read/glob/grep only inside frozen snapshot; no shell, browser, web, MCP or writes'
    request['batch'] = 'one new request after v1 guard stop; no retry or added files'
    canonical = json.dumps(request, sort_keys=True, separators=(',', ':')).encode()
    digest = hashlib.sha256(canonical).hexdigest()
    NEW.write_text(json.dumps({'request': request, 'request_sha256': digest},
                              sort_keys=True, indent=2) + '\n')
    print(digest)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Explicit HEAD-only provenance check for the pinned acquired Qwen snapshot."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request


REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / 'model-manifests/acquisition-proposals/qwen3-vl-4b-mlx-4bit-2026-11-01.json'
ROOT = Path('/Volumes/T7/aegis-360-items')
OUTPUT = ROOT / 'build/stage-a-qwen-upstream-content-v1/result.json'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def local_hashes(path: Path) -> tuple[int, str, str]:
    size = path.stat().st_size
    sha256 = hashlib.sha256()
    git_blob = hashlib.sha1(b'blob ' + str(size).encode() + b'\0')
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            sha256.update(chunk)
            git_blob.update(chunk)
    return size, sha256.hexdigest(), git_blob.hexdigest()


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit('upstream result exists; inspect before retry')
    manifest_bytes = MANIFEST.read_bytes()
    manifest = json.loads(manifest_bytes)
    source = Path(manifest['destination_root'])
    progress = json.loads((source / 'acquisition-progress.json').read_text())
    if progress['manifest_sha256'] != hashlib.sha256(manifest_bytes).hexdigest():
        raise SystemExit('acquisition manifest changed')
    records = {r['file']: r for r in progress['files']}
    opener = urllib.request.build_opener(NoRedirect)
    checked = []
    for name in manifest['files']:
        path = source / name
        size, sha256, git_blob = local_hashes(path)
        if records[name]['sha256'] != sha256 or records[name]['bytes'] != size:
            raise SystemExit(f'local acquisition record changed: {name}')
        request = urllib.request.Request(manifest['source_base_url'] + name,
                                         method='HEAD')
        try:
            response = opener.open(request, timeout=20)
        except urllib.error.HTTPError as error:
            response = error
        if response.status not in (302, 307):
            raise SystemExit(f'unexpected source status: {name}: {response.status}')
        header = response.headers.get('X-Linked-Etag', '').strip('"').lower()
        upstream_size = int(response.headers.get('X-Linked-Size', '-1'))
        method = 'sha256' if len(header) == 64 else 'git_blob_sha1' if len(header) == 40 else ''
        observed = sha256 if method == 'sha256' else git_blob
        if not method or upstream_size != size or header != observed:
            raise SystemExit(f'upstream content mismatch: {name}')
        checked.append({'file': name, 'bytes': size, 'method': method,
                        'upstream_etag': header, 'local_sha256': sha256})
        print(f'UPSTREAM_MATCH {name} {method} {size}', flush=True)
    OUTPUT.parent.mkdir(parents=True)
    OUTPUT.write_text(json.dumps({'state': 'pass', 'source_revision':
        manifest['source_revision'], 'manifest_sha256': progress['manifest_sha256'],
        'checked': checked}, sort_keys=True, indent=2))
    print(f'upstream verified {len(checked)} files')


if __name__ == '__main__':
    main()

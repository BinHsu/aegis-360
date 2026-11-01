#!/usr/bin/env python3
"""Acquire one owner-approved pinned public model snapshot into the T7 data root."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import urllib.parse
import urllib.request


REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / 'model-manifests/acquisition-proposals/qwen3-vl-4b-mlx-4bit-2026-11-01.json'
BINDING = REPO / '.task-ledger/qwen3-vl-acquisition-code.json'
CHUNK = 1024 * 1024


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(CHUNK), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit('usage: acquire_stage_a_qwen3_vl_candidate.py OWNER_CODE')
    raw = MANIFEST.read_bytes()
    manifest = json.loads(raw)
    binding = json.loads(BINDING.read_text())
    if (sys.argv[1] != binding['code'] or binding['status'] != 'pending'
            or hashlib.sha256(raw).hexdigest() != binding['manifest_sha256']
            or manifest['destination_root'] != binding['destination_root']
            or manifest['source_revision'] != binding['revision']):
        raise SystemExit('owner code, manifest or destination binding changed')
    root = Path(manifest['destination_root'])
    if len(manifest['files']) != len(set(manifest['files'])) or not all(
            name and '/' not in name and name not in ('.', '..')
            for name in manifest['files']):
        raise SystemExit('unsafe file list')
    limit = manifest['max_total_download_bytes']
    if shutil.disk_usage(root.parent).free < limit + 1024**3:
        raise SystemExit('less than cap plus 1 GiB free on T7')
    records = []
    total = 0
    if root.exists():
        progress_path = root / 'acquisition-progress.json'
        if not progress_path.is_file():
            raise SystemExit('existing destination has no owned progress record')
        progress = json.loads(progress_path.read_text())
        if progress['manifest_sha256'] != binding['manifest_sha256']:
            raise SystemExit('existing destination has different manifest')
        records = progress['files']
        if [r['file'] for r in records] != manifest['files'][:len(records)]:
            raise SystemExit('existing progress is not a manifest prefix')
        allowed = {'acquisition-progress.json'} | {r['file'] for r in records}
        if {p.name for p in root.iterdir()} != allowed:
            raise SystemExit('existing destination contains unknown or partial files')
        for record in records:
            path = root / record['file']
            if (path.stat().st_size != record['bytes'] or
                    file_sha256(path) != record['sha256']):
                raise SystemExit('existing file failed recovery hash check')
            total += record['bytes']
        if total != progress['total_received_bytes']:
            raise SystemExit('existing progress byte total mismatch')
        print(json.dumps({'recovered_verified_files': len(records),
                          'total_received_bytes': total}), flush=True)
    else:
        root.mkdir(mode=0o700)
    base = manifest['source_base_url']
    for name in manifest['files'][len(records):]:
        url = base + urllib.parse.quote(name)
        request = urllib.request.Request(url, headers={'User-Agent': 'aegis360-pinned-model-acquisition/1'})
        partial = root / (name + '.partial')
        destination = root / name
        digest = hashlib.sha256()
        size = 0
        started = time.monotonic()
        with urllib.request.urlopen(request, timeout=45) as response:
            resolved = urllib.parse.urlparse(response.url)
            host = resolved.hostname or ''
            if resolved.scheme != 'https' or not (
                    host == 'huggingface.co' or host.endswith('.huggingface.co')
                    or host in ('us.aws.cdn.hf.co', 'us.gcp.cdn.hf.co',
                                'cdn-lfs-us-1.hf.co', 'cdn-lfs-eu-1.hf.co')
                    or host.endswith('.xethub.hf.co')):
                raise SystemExit(f'unexpected redirect host for {name}: {host}')
            with partial.open('xb') as output:
                next_report = 64 * 1024**2
                while chunk := response.read(CHUNK):
                    size += len(chunk)
                    total += len(chunk)
                    if total > limit:
                        raise SystemExit('download cap exceeded; partial files retained')
                    output.write(chunk)
                    digest.update(chunk)
                    if size >= next_report:
                        print(json.dumps({'file': name, 'received_bytes': size,
                                          'total_received_bytes': total}), flush=True)
                        next_report += 64 * 1024**2
                output.flush()
                os.fsync(output.fileno())
        os.link(partial, destination)
        partial.unlink()
        record = {'file': name, 'bytes': size, 'sha256': digest.hexdigest(),
                  'elapsed_seconds': round(time.monotonic() - started, 3)}
        records.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)
        (root / 'acquisition-progress.json').write_text(json.dumps({
            'manifest_sha256': binding['manifest_sha256'], 'files': records,
            'total_received_bytes': total}, sort_keys=True, indent=2))
    binding['status'] = 'acquired_unverified'
    BINDING.write_text(json.dumps(binding, sort_keys=True, indent=2))
    print(json.dumps({'state': 'acquired_unverified', 'files': len(records),
                      'total_received_bytes': total}), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

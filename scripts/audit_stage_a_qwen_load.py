#!/usr/bin/env python3
"""Bind the acquired Qwen files and corrected local load probe to one audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items')
MODEL = ROOT / 'models/qwen3-vl-4b-instruct-mlx-4bit'
BUILD = ROOT / 'build/stage-a-qwen-load-probe-v2'
OUTPUT = ROOT / 'build/stage-a-qwen-load-audit-v1/result.json'
METALLIB_SHA = '8f042bff23726e999c5f1a37a9acf454b057d7f42a4a7dbefd22d5a2b133ba59'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit('audit exists; inspect before retry')
    manifest = REPO / 'model-manifests/acquisition-proposals/qwen3-vl-4b-mlx-4bit-2026-11-01.json'
    manifest_hash = sha(manifest)
    acquisition = json.loads((MODEL / 'acquisition-progress.json').read_text())
    upstream = json.loads((ROOT / 'build/stage-a-qwen-upstream-content-v1/result.json').read_text())
    build = json.loads((BUILD / 'status.json').read_text())
    run = json.loads((BUILD / 'load-run/result.json').read_text())
    if (acquisition['manifest_sha256'] != manifest_hash or
            upstream['manifest_sha256'] != manifest_hash or
            upstream['state'] != 'pass' or len(upstream['checked']) != 16 or
            build['state'] != 'success' or run['state'] != 'load_pass'):
        raise SystemExit('manifest, source, build or load state invalid')
    files = []
    for record, source_record in zip(acquisition['files'], upstream['checked'], strict=True):
        path = MODEL / record['file']
        if (record['file'] != source_record['file'] or
                record['sha256'] != source_record['local_sha256'] or
                path.stat().st_size != record['bytes'] or sha(path) != record['sha256']):
            raise SystemExit(f'model file changed: {record["file"]}')
        files.append({'file': record['file'], 'sha256': record['sha256'],
                      'bytes': record['bytes'], 'mtime_ns': path.stat().st_mtime_ns})
    source = REPO / 'tools/stage_a_vlm/StageAQwenLoadProbeMain.swift'
    copied = BUILD / 'Sources/stage-a-qwen-load-probe/StageAQwenLoadProbeMain.swift'
    source_hash = build['source_sha256']['StageAQwenLoadProbeMain.swift']
    if sha(source) != source_hash or sha(copied) != source_hash:
        raise SystemExit('reviewed source differs from built source')
    binary = BUILD / 'runtime/stage-a-qwen-load-probe'
    metallib = BUILD / 'runtime/default.metallib'
    if sha(binary) != build['binary_sha256'] or sha(metallib) != METALLIB_SHA:
        raise SystemExit('runtime binary or Metal library changed')
    loader = ROOT / 'build/stage-a-guided-choice-trace-v1/packages/mlx-swift-lm/Libraries/MLXLMCommon/Load.swift'
    if sha(loader) != sha(ROOT / 'sources/mlx-swift-lm-3.32.3/Libraries/MLXLMCommon/Load.swift'):
        raise SystemExit('built dependency loader differs from pinned source')
    result = {'state': 'post_load_artifact_audit_pass',
              'scope': 'current post-load hashes; does not prove image inference',
              'manifest_sha256': manifest_hash, 'files': files,
              'build_source_sha256': source_hash,
              'runtime_binary_sha256': build['binary_sha256'],
              'runtime_metallib_sha256': METALLIB_SHA,
              'built_loader_source_sha256': sha(loader),
              'load_result': run}
    OUTPUT.parent.mkdir(parents=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2))
    print('post-load artifact audit passed', len(files), 'files')


if __name__ == '__main__':
    main()

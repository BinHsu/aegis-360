#!/usr/bin/env python3
"""Reverify pinned bytes and tensor spans, then make a separate read-only runtime."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape


def tensor_header(path):
    with path.open('rb') as stream:
        size = struct.unpack('<Q', stream.read(8))[0]
        if not 0 < size <= 16 * 1024 * 1024:
            raise ValueError('invalid header length')
        header = json.loads(stream.read(size))
    spans = []
    widths = {'F32': 4, 'F16': 2, 'BF16': 2, 'U32': 4, 'I32': 4,
              'U8': 1, 'I8': 1, 'I64': 8, 'U64': 8, 'BOOL': 1}
    for name, tensor in header.items():
        if name == '__metadata__':
            continue
        shape = tensor['shape']
        if any(type(n) is not int or n < 0 for n in shape):
            raise ValueError('invalid shape')
        start, end = tensor['data_offsets']
        if type(start) is not int or type(end) is not int or start < 0:
            raise ValueError('invalid offsets')
        if end - start != math.prod(shape) * widths[tensor['dtype']]:
            raise ValueError('tensor size mismatch')
        spans.append((start, end, name))
    cursor = 0
    for start, end, _ in sorted(spans):
        if start != cursor:
            raise ValueError('tensor gap or overlap')
        cursor = end
    if cursor + 8 + size != path.stat().st_size:
        raise ValueError('payload size mismatch')
    return {name for _, _, name in spans}


def main():
    proposal = json.loads((REPO / 'model-manifests/acquisition-proposals/qwen3-vl-8b-mlx-4bit-2026-11-20.json').read_text())
    source = Path(proposal['destination_root'])
    target = source.parents[1] / 'build/stage-a-qwen8b-model-runtime-v1'
    status = json.loads((source / 'acquisition-status.json').read_text())
    recovery = sys.argv[1:] == ['--recover-dotfile-copy']
    if sys.argv[1:] and not recovery:
        raise ValueError('unknown arguments')
    if status['state'] != 'acquired_verified_bytes' or (target.exists() and not recovery):
        raise ValueError('acquisition incomplete or destination already exists')
    observed = []
    all_names = set()
    tensors = {}
    for entry in proposal['files']:
        path = source / entry['name']
        if path.is_symlink() or path.stat().st_size != entry['bytes']:
            raise ValueError('source shape mismatch')
        sha = hashlib.sha256()
        git = hashlib.sha1(f"blob {entry['bytes']}\0".encode())
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
                sha.update(block)
                git.update(block)
        if 'sha256' in entry:
            if sha.hexdigest() != entry['sha256']:
                raise ValueError('source SHA mismatch')
        elif git.hexdigest() != entry['git_blob_sha1']:
            raise ValueError('source Git blob mismatch')
        observed.append({'name': entry['name'], 'sha256': sha.hexdigest(), 'bytes': entry['bytes']})
        if path.suffix == '.safetensors':
            names = tensor_header(path)
            if all_names & names:
                raise ValueError('duplicate shard tensors')
            all_names |= names
            tensors[path.name] = len(names)
    index = json.loads((source / 'model.safetensors.index.json').read_text())
    missing = sorted({v for v in index['weight_map'].values() if not (source / v).exists()})
    if not missing:
        raise ValueError('expected documented stale index changed')
    runtime_entries = [e for e in observed if e['name'] != '.gitattributes']
    if recovery:
        if {p.name for p in target.iterdir()} != {e['name'] for e in observed}:
            raise ValueError('recovery inventory differs')
        dotfile = target / '.gitattributes'
        expected = next(e for e in observed if e['name'] == '.gitattributes')
        if hashlib.sha256(dotfile.read_bytes()).hexdigest() != expected['sha256']:
            raise ValueError('recovery metadata changed')
        retained = target.parent / 'stage-a-qwen8b-runtime-copy-metadata-v1'
        retained.mkdir(mode=0o700)
        target.chmod(0o755)
        dotfile.rename(retained / 'gitattributes')
    else:
        target.mkdir(mode=0o700)
        for entry in runtime_entries:
            destination = target / entry['name']
            shutil.copyfile(source / entry['name'], destination)
            destination.chmod(0o444)
    target.chmod(0o555)
    manifest = _observe_asset_manifest_shape(root=target, asset_kind='model')
    actual = {e['relative_path']: e['sha256'] for e in manifest['entries']}
    if actual != {e['name']: e['sha256'] for e in runtime_entries}:
        raise ValueError('runtime copy mismatch')
    record = {'state': 'verified_bytes_and_headers', 'files': observed,
              'tensor_counts': tensors, 'total_tensors': len(all_names),
              'stale_index_missing_shards': missing,
              'index_tensor_overlap': len(all_names & set(index['weight_map'])),
              'loader_policy': 'existing automatic fallback to conventional model*.safetensors; verify all parameters and materialize at load',
              'limitations': 'Header structure and hashes do not prove model behavior or load compatibility.'}
    output = REPO / 'docs/experiments'
    (output / 'stage-a-qwen8b-acquisition-audit-v1.json').write_text(json.dumps(record, indent=2, sort_keys=True)+'\n')
    (output / 'stage-a-qwen8b-model-v1-manifest.json').write_text(json.dumps(manifest, sort_keys=True, separators=(',', ':')))
    print(json.dumps({k: v for k, v in record.items() if k != 'files'}))


if __name__ == '__main__':
    main()

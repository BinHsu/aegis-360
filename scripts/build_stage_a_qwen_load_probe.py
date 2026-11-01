#!/usr/bin/env python3
"""Build a pinned, offline, local-only Qwen3-VL load probe on T7."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess


REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-qwen-load-probe-v2'
XCODE = ROOT / 'toolchains/xcode-27.2-rc/Xcode.app/Contents/Developer'
METALLIB = ROOT / 'build/mlx-swift-lm-stage-a-3.32.3-v5-shaders/default.metallib'
EXPECTED_METALLIB = '8f042bff23726e999c5f1a37a9acf454b057d7f42a4a7dbefd22d5a2b133ba59'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    if STAGE.exists():
        raise SystemExit('probe build exists; inspect before retry')
    if sha(METALLIB) != EXPECTED_METALLIB:
        raise SystemExit('pinned Metal library changed')
    sources = STAGE / 'Sources/stage-a-qwen-load-probe'
    sources.mkdir(parents=True)
    source_hashes = {}
    for name in ('TokenizerBridge.swift', 'StageAQwenLoadProbeMain.swift'):
        source = REPO / 'tools/stage_a_vlm' / name
        shutil.copy2(source, sources / name)
        source_hashes[name] = sha(source)
    (STAGE / 'Package.swift').write_text('''// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "stage-a-qwen-load-probe", platforms: [.macOS(.v14)],
 dependencies: [.package(path: "../stage-a-guided-choice-trace-v1/packages/mlx-swift-lm"),
                .package(path: "../stage-a-guided-choice-trace-v1/packages/mlx-swift"),
                .package(path: "../stage-a-tokenizer-1.3.0-v3/packages/swift-transformers")],
 targets: [.executableTarget(name: "stage-a-qwen-load-probe", dependencies: [
             .product(name: "MLXVLM", package: "mlx-swift-lm"),
             .product(name: "MLXLMCommon", package: "mlx-swift-lm"),
             .product(name: "Tokenizers", package: "swift-transformers"),
             .product(name: "MLX", package: "mlx-swift")])])
''')
    for name in ('tmp', 'cache', 'runtime'):
        (STAGE / name).mkdir()
    env = os.environ.copy()
    env.update(DEVELOPER_DIR=str(XCODE), TMPDIR=str(STAGE / 'tmp') + '/',
               XDG_CACHE_HOME=str(STAGE / 'cache'))
    swift = XCODE / 'Toolchains/XcodeDefault.xctoolchain/usr/bin/swift'
    prefix = ['/usr/bin/sandbox-exec', '-p', '(version 1)(allow default)(deny network*)', str(swift)]
    opts = ['--package-path', str(STAGE), '--scratch-path', str(STAGE / 'scratch'),
            '--cache-path', str(STAGE / 'cache'), '--disable-sandbox']
    graph = subprocess.run(prefix + ['package'] + opts + ['show-dependencies', '--format', 'json'],
                           cwd=STAGE, env=env, capture_output=True, text=True, timeout=90)
    (STAGE / 'graph.log').write_text(graph.stderr)
    if graph.returncode:
        raise SystemExit('offline package graph failed')
    def local_only(node: object) -> None:
        if isinstance(node, dict):
            if str(node.get('url', '')).startswith(('http:', 'https:')):
                raise SystemExit('remote package in graph')
            for value in node.values():
                local_only(value)
        elif isinstance(node, list):
            for value in node:
                local_only(value)
    local_only(json.loads(graph.stdout))
    with (STAGE / 'build.log').open('w') as output:
        build = subprocess.run(prefix + ['build'] + opts +
                               ['--skip-update', '--build-system', 'native',
                                '--product', 'stage-a-qwen-load-probe', '--jobs', '2'],
                               cwd=STAGE, env=env, stdout=output,
                               stderr=subprocess.STDOUT, timeout=900)
    if build.returncode:
        raise SystemExit(f'offline build failed: {build.returncode}; inspect build.log')
    binary = STAGE / 'scratch/arm64-apple-macosx/debug/stage-a-qwen-load-probe'
    if struct.unpack('<IiiI', binary.read_bytes()[:16]) != (0xFEEDFACF, 0x0100000C, 0, 2):
        raise SystemExit('binary is not thin ARM64 Mach-O')
    shutil.copy2(binary, STAGE / 'runtime/stage-a-qwen-load-probe')
    shutil.copy2(METALLIB, STAGE / 'runtime/default.metallib')
    (STAGE / 'runtime/stage-a-qwen-load-probe').chmod(0o555)
    (STAGE / 'runtime/default.metallib').chmod(0o444)
    (STAGE / 'status.json').write_text(json.dumps({
        'state': 'success', 'source_sha256': source_hashes,
        'binary_sha256': sha(binary)}, sort_keys=True, indent=2))
    print('qwen load probe built', sha(binary))


if __name__ == '__main__':
    main()

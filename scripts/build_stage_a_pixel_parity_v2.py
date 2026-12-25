#!/usr/bin/env python3
"""Build the offline Qwen six-image Stage A synthetic adapter on T7."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys


REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-pixel-parity-adapter-v2'
CHOICE = ROOT / 'build/stage-a-guided-choice-trace-v1'
TOKENIZER = ROOT / 'build/stage-a-tokenizer-1.3.0-v3'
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
        raise SystemExit('six-row adapter stage exists; inspect before retry')
    if json.loads((CHOICE / 'status.json').read_text())['state'] != 'success':
        raise SystemExit('guided trace dependency not verified')
    if json.loads((TOKENIZER / 'build-status.json').read_text())['state'] != 'success':
        raise SystemExit('tokenizer dependency not verified')
    if sha(METALLIB) != EXPECTED_METALLIB:
        raise SystemExit('Metal library changed')
    # Isolate the package patch; all earlier runtimes and shared callers stay intact.
    packages = ROOT / 'build/stage-a-qwen-pillow-packages-v1'
    packages.mkdir()
    original = CHOICE / 'packages/mlx-swift-lm'
    copied = packages / 'mlx-swift-lm'
    shutil.copytree(original, copied, ignore=shutil.ignore_patterns('.git', '.build'))
    for sibling in ('mlx-swift', 'swift-syntax'):
        (packages / sibling).symlink_to(CHOICE / 'packages' / sibling, target_is_directory=True)
    source = copied / 'Libraries/MLXVLM/Models/Qwen3VL.swift'
    before = source.read_text()
    old = 'MediaProcessing.resampleBicubic(\n                MediaProcessing.inSRGBToneCurveSpace($0), to: targetSize)'
    new = 'Self.pillowBicubic(\n                MediaProcessing.inSRGBToneCurveSpace($0), to: targetSize)'
    if before.count(old) != 1:
        raise ValueError('Qwen image resampling call changed')
    helper = '''
    // Explicit Pillow-compatible coefficients for Qwen3 image inputs only.
    private static func pillowBicubic(_ image: CIImage, to size: CGSize) -> CIImage {
        let filter = CIFilter.bicubicScaleTransform()
        filter.inputImage = image
        let yScale = size.height / image.extent.height
        filter.scale = Float(yScale)
        filter.aspectRatio = Float((size.width / image.extent.width) / yScale)
        filter.parameterB = 0
        filter.parameterC = 0.5
        return filter.outputImage!.cropped(to: CGRect(origin: .zero, size: size))
    }
'''
    marker = 'public struct Qwen3VLProcessor: UserInputProcessor {'
    if before.count(marker) != 1:
        raise ValueError('Qwen processor declaration changed')
    after = before.replace('import CoreImage\n', 'import CoreImage\nimport CoreImage.CIFilterBuiltins\n').replace(old, new).replace(marker, marker + helper)
    source.write_text(after)
    (packages / 'patch-receipt.json').write_text(json.dumps({
        'before_sha256': hashlib.sha256(before.encode()).hexdigest(),
        'after_sha256': sha(source), 'scope': 'Qwen3VLProcessor image bicubic coefficients only',
        'shared_source_sha256': sha(original / 'Libraries/MLXVLM/Models/Qwen3VL.swift')}, indent=2))
    sources = STAGE / 'Sources/stage-a-pixel-parity-adapter-v2'
    probe = STAGE / 'Sources/StageAProbe'
    sources.mkdir(parents=True)
    (probe / 'include').mkdir(parents=True)
    source_hashes = {}
    for name in ('TokenizerBridge.swift',
                 'StageAAdapterRequest.swift', 'StageAResolvedMedia.swift',
                 'StageAPixelParityV2Main.swift'):
        path = REPO / 'tools/stage_a_vlm' / name
        shutil.copy2(path, sources / name)
        source_hashes[name] = sha(path)
    for name in ('sparse_story_synthetic_adapter_fixture.c', 'seatbelt_feasibility_probe.c'):
        path = REPO / 'tools' / name
        shutil.copy2(path, probe / name)
        source_hashes[name] = sha(path)
    shutil.copy2(REPO / 'tools/stage_a_vlm/StageAProbe.h', probe / 'include/StageAProbe.h')
    (STAGE / 'Package.swift').write_text('''// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "stage-a-pixel-parity-adapter-v2", platforms: [.macOS(.v14)],
 dependencies: [.package(path: "../stage-a-qwen-pillow-packages-v1/mlx-swift-lm"),
                .package(path: "../stage-a-guided-choice-trace-v1/packages/mlx-swift"),
                .package(path: "../stage-a-tokenizer-1.3.0-v3/packages/swift-transformers")],
 targets: [.target(name: "StageAProbe", exclude: ["seatbelt_feasibility_probe.c"],
                   publicHeadersPath: "include",
                   cSettings: [.define("AEGIS_PROBE_ENTRY", to: "aegis_probe_dispatch")]),
           .executableTarget(name: "stage-a-pixel-parity-adapter-v2", dependencies: [
             "StageAProbe", .product(name: "MLXVLM", package: "mlx-swift-lm"),
             .product(name: "MLXLMCommon", package: "mlx-swift-lm"),
             .product(name: "MLXGuidedGeneration", package: "mlx-swift-lm"),
             .product(name: "Tokenizers", package: "swift-transformers"),
             .product(name: "MLX", package: "mlx-swift")])])
''')
    for name in ('tmp', 'cache', 'runtime'):
        (STAGE / name).mkdir()
    env = os.environ.copy()
    env.update(DEVELOPER_DIR=str(XCODE), TMPDIR=str(STAGE / 'tmp') + '/',
               XDG_CACHE_HOME=str(STAGE / 'cache'),
               CLANG_MODULE_CACHE_PATH=str(STAGE / 'cache/clang'))
    swift = XCODE / 'Toolchains/XcodeDefault.xctoolchain/usr/bin/swift'
    prefix = ['/usr/bin/sandbox-exec', '-p', '(version 1)(allow default)(deny network*)', str(swift)]
    opts = ['--package-path', str(STAGE), '--scratch-path', str(ROOT / 'build/stage-a-grammar-replay-v1/scratch'),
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
                                '--product', 'stage-a-pixel-parity-adapter-v2', '--jobs', '2'],
                               cwd=STAGE, env=env, stdout=output,
                               stderr=subprocess.STDOUT, timeout=900)
    if build.returncode:
        raise SystemExit(f'offline build failed: {build.returncode}; inspect build.log')
    binary = ROOT / 'build/stage-a-grammar-replay-v1/scratch/arm64-apple-macosx/debug/stage-a-pixel-parity-adapter-v2'
    if struct.unpack('<IiiI', binary.read_bytes()[:16]) != (0xFEEDFACF, 0x0100000C, 0, 2):
        raise SystemExit('binary is not thin ARM64 Mach-O')
    shutil.copy2(binary, STAGE / 'runtime/stage-a-pixel-parity-adapter-v2')
    shutil.copy2(METALLIB, STAGE / 'runtime/default.metallib')
    (STAGE / 'runtime/stage-a-pixel-parity-adapter-v2').chmod(0o555)
    (STAGE / 'runtime/default.metallib').chmod(0o444)
    (STAGE / 'status.json').write_text(json.dumps({
        'state': 'success', 'source_sha256': source_hashes,
        'binary_sha256': sha(binary)}, sort_keys=True, indent=2))
    (STAGE / 'runtime').chmod(0o555)
    print('Qwen six-row adapter built', sha(binary))


if __name__ == '__main__':
    main()

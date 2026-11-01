#!/usr/bin/env python3
"""Build an isolated, offline guided-value trace from the pinned Stage A sources."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path('/Volumes/T7/aegis-360-items')
REPO = Path(__file__).resolve().parents[1]
STAGE = ROOT / 'build/stage-a-guided-choice-trace-v1'
UPSTREAM = ROOT / 'build/mlx-swift-lm-stage-a-3.32.3-v4/packages'
TOKENIZER = ROOT / 'build/stage-a-tokenizer-1.3.0-v3/packages/swift-transformers'
XCODE = ROOT / 'toolchains/xcode-27.2-rc/Xcode.app/Contents/Developer'
METALLIB = ROOT / 'build/mlx-swift-lm-stage-a-3.32.3-v5-shaders/default.metallib'
EXPECTED_METALLIB = '8f042bff23726e999c5f1a37a9acf454b057d7f42a4a7dbefd22d5a2b133ba59'


def replace_once(value: str, old: str, new: str) -> str:
    if value.count(old) != 1:
        raise RuntimeError(f'expected one patch anchor, got {value.count(old)}: {old[:50]}')
    return value.replace(old, new)


def main() -> None:
    if STAGE.exists():
        raise SystemExit('trace stage exists; inspect before rebuilding')
    if hashlib.sha256(METALLIB.read_bytes()).hexdigest() != EXPECTED_METALLIB:
        raise SystemExit('Metal library hash changed')
    for status in (ROOT / 'build/mlx-swift-lm-stage-a-3.32.3-v4/status.json',
                   ROOT / 'build/stage-a-tokenizer-1.3.0-v3/build-status.json'):
        if json.loads(status.read_text())['state'] != 'success':
            raise SystemExit(f'unverified dependency: {status}')
    subprocess.run([sys.executable, str(REPO / 'scripts/check_stage_a_model_assets.py')], check=True)

    stage_source = STAGE / 'packages/mlx-swift-lm'
    stage_source.parent.mkdir(parents=True)
    shutil.copytree(UPSTREAM / 'mlx-swift-lm', stage_source)
    for name in ('mlx-swift', 'swift-syntax', 'swift-numerics'):
        (STAGE / 'packages' / name).symlink_to(UPSTREAM / name, target_is_directory=True)
    for name in ('EventSource', 'swift-collections', 'swift-crypto',
                 'swift-huggingface', 'swift-jinja', 'swift-transformers', 'yyjson'):
        source = TOKENIZER.parent / name
        (STAGE / 'packages' / name).symlink_to(source, target_is_directory=True)
    loop_path = stage_source / 'Libraries/MLXGuidedGeneration/GuidedGenerationLoop.swift'
    loop = loop_path.read_text()
    loop = replace_once(loop, '            let token = applyMaskAndSample(\n', '''            // Synthetic-only readout. The production adapter never binds a sink.
            if let diagnosticSink, mask.needsApply, let maskArray {
                let fields = ["status", "early_state_coherence", "late_state_coherence",
                              "activity_relation", "setting_relation",
                              "anonymous_participant_configuration", "transition_support",
                              "viewpoint_change", "foreground_rearrangement",
                              "exposure_or_palette_change", "capture_or_projection_artifact"]
                let field = fields.last { accumulatedText.contains("\\\"\\($0)\\\"") }
                if let field, diagnosticSink.choiceCount(for: field) < 8 {
                    let raw = logits[0..., -1, 0...].asType(.float32).asArray(Float.self)
                    let gated = (logits[0..., -1, 0...] + maskArray)
                        .asType(.float32).asArray(Float.self)
                    let ranked = gated.enumerated().filter { $0.element.isFinite }
                        .sorted { $0.element > $1.element }.prefix(5)
                    let candidates: [[String: Any]] = ranked.map { candidate in
                        ["token_id": candidate.offset,
                         "token_fragment": context.tokenizer.decode(
                            tokenIds: [candidate.offset], skipSpecialTokens: false),
                         "raw_score": raw[candidate.offset],
                         "masked_score": candidate.element]
                    }
                    diagnosticSink.recordChoice([
                        "field": field, "token_index": tokenCount,
                        "prefix_tail": String(accumulatedText.suffix(100)),
                        "bias_zone": activeBias == nil ? "none" : "active",
                        "candidates": candidates])
                }
            }
            let token = applyMaskAndSample(
''')
    loop_path.write_text(loop)
    sink_path = stage_source / 'Libraries/MLXGuidedGeneration/GuidedGenerationDiagnosticSink.swift'
    sink = sink_path.read_text()
    sink = replace_once(sink, '    // MARK: Recording (called from generation; no-ops when the sink is unbound)\n', '''    public private(set) var choiceRecords: [[String: Any]] = []

    public func choiceCount(for field: String) -> Int {
        choiceRecords.filter { ($0["field"] as? String) == field }.count
    }

    public func recordChoice(_ value: [String: Any]) {
        choiceRecords.append(value)
    }

    // MARK: Recording (called from generation; no-ops when the sink is unbound)
''')
    sink_path.write_text(sink)

    sources = STAGE / 'Sources/stage-a-guided-adapter'
    sources.mkdir(parents=True)
    copied = {}
    for name in ('TokenizerBridge.swift', 'StageAFrameSequence.swift',
                 'StageASmolProcessorRegistry.swift', 'StageAAdapterRequest.swift',
                 'StageAResolvedMedia.swift'):
        source = REPO / 'tools/stage_a_vlm' / name
        shutil.copy2(source, sources / name)
        copied[name] = hashlib.sha256(source.read_bytes()).hexdigest()
    main_source = REPO / 'tools/stage_a_vlm/StageAGuidedMetricsAdapterMain.swift'
    main = main_source.read_text()
    main = replace_once(main, '        let output: String = try await container.perform(nonSendable: prepared) {',
                        '        let trace = GuidedGenerationDiagnosticSink()\n'
                        '        let output: String = try await container.perform(nonSendable: prepared) {')
    main = replace_once(main, '            try GuidedGenerationLoop.run(\n',
                        '            try GuidedGenerationDiagnosticSink.$current.withValue(trace) {\n'
                        '            try GuidedGenerationLoop.run(\n')
    main = replace_once(main, '            return text\n        }\n',
                        '            }\n            return text\n        }\n')
    main = replace_once(main, '        try writeMetrics()\n', '''        try writeMetrics()
        let traceData = try JSONSerialization.data(withJSONObject: [
            "schema_version": "aegis360.stage-a-guided-choice-trace.v1",
            "choices": trace.choiceRecords], options: [.sortedKeys])
        guard let temporary = ProcessInfo.processInfo.environment["TMPDIR"],
              temporary.hasPrefix("/Volumes/T7/aegis-360-items/") else {
            throw StageAAdapterRequestError.invalid
        }
        let tracePath = URL(fileURLWithPath: temporary, isDirectory: true)
            .deletingLastPathComponent().appending(component: "choice-trace.json")
        try traceData.write(to: tracePath, options: .atomic)
''')
    (sources / 'StageAGuidedMetricsAdapterMain.swift').write_text(main)
    copied['StageAGuidedMetricsAdapterMain.swift'] = hashlib.sha256(main_source.read_bytes()).hexdigest()
    probe = STAGE / 'Sources/StageAProbe'
    (probe / 'include').mkdir(parents=True)
    for name in ('sparse_story_synthetic_adapter_fixture.c', 'seatbelt_feasibility_probe.c'):
        shutil.copy2(REPO / 'tools' / name, probe / name)
    shutil.copy2(REPO / 'tools/stage_a_vlm/StageAProbe.h', probe / 'include/StageAProbe.h')
    (STAGE / 'Package.swift').write_text('''// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "stage-a-guided-choice-trace", platforms: [.macOS(.v14)],
 dependencies: [.package(path: "packages/mlx-swift-lm"),
                .package(path: "packages/mlx-swift"),
                .package(path: "packages/swift-transformers")],
 targets: [.target(name: "StageAProbe", exclude: ["seatbelt_feasibility_probe.c"],
                   publicHeadersPath: "include",
                   cSettings: [.define("AEGIS_PROBE_ENTRY", to: "aegis_probe_dispatch")]),
           .executableTarget(name: "stage-a-guided-adapter", dependencies: [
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
               XDG_CACHE_HOME=str(STAGE / 'cache'))
    swift = XCODE / 'Toolchains/XcodeDefault.xctoolchain/usr/bin/swift'
    common = ['/usr/bin/sandbox-exec', '-p', '(version 1)(allow default)(deny network*)',
              str(swift)]
    args = ['--package-path', str(STAGE), '--scratch-path', str(STAGE / 'scratch'),
            '--cache-path', str(STAGE / 'cache'), '--disable-sandbox']
    graph = subprocess.run(common + ['package'] + args + ['show-dependencies', '--format', 'json'],
                           cwd=STAGE, env=env, capture_output=True, text=True, timeout=90)
    (STAGE / 'graph.log').write_text(graph.stderr)
    if graph.returncode:
        raise SystemExit('offline dependency graph failed')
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
    result = subprocess.run(common + ['build'] + args +
                            ['--skip-update', '--build-system', 'native',
                             '--product', 'stage-a-guided-adapter', '--jobs', '2'],
                            cwd=STAGE, env=env, stdout=(STAGE / 'build.log').open('w'),
                            stderr=subprocess.STDOUT, timeout=900)
    if result.returncode:
        raise SystemExit(f'build failed: {result.returncode}; inspect build.log')
    binary = STAGE / 'scratch/arm64-apple-macosx/debug/stage-a-guided-adapter'
    shutil.copy2(binary, STAGE / 'runtime/stage-a-guided-adapter')
    shutil.copy2(METALLIB, STAGE / 'runtime/default.metallib')
    (STAGE / 'runtime/stage-a-guided-adapter').chmod(0o555)
    (STAGE / 'runtime/default.metallib').chmod(0o444)
    (STAGE / 'status.json').write_text(json.dumps({
        'state': 'success', 'source_sha256': copied,
        'loop_sha256': hashlib.sha256(loop_path.read_bytes()).hexdigest(),
        'sink_sha256': hashlib.sha256(sink_path.read_bytes()).hexdigest(),
        'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest()}, indent=2))
    print('choice trace adapter built')


if __name__ == '__main__':
    main()

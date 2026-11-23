import CoreImage
import CryptoKit
import Darwin
import Foundation
import MLX
import MLXGuidedGeneration
import MLXLMCommon
import MLXVLM
import StageAProbe

@main
struct StageAQwen8BLoadAdapterMain {
    static func main() async {
        if CommandLine.arguments.count > 1 {
            exit(aegis_probe_dispatch(CommandLine.argc, CommandLine.unsafeArgv))
        }
        do {
            try await run()
        } catch {
            exit(3)
        }
    }

    static func run() async throws {
        guard CommandLine.arguments.count == 1,
              CommandLine.arguments[0].hasPrefix("/") else {
            throw StageAAdapterRequestError.invalid
        }
        var requestData = Data()
        while let part = try FileHandle.standardInput.read(
            upToCount: 65_537 - requestData.count), !part.isEmpty {
            requestData.append(part)
            if requestData.count > 65_536 { break }
        }
        let request = try StageAAdapterRequest.parse(requestData)
        let modelRoot = URL(fileURLWithPath: request.modelRoot, isDirectory: true)
        let runtimeRoot = URL(fileURLWithPath: CommandLine.arguments[0])
            .deletingLastPathComponent()
        let library = runtimeRoot.appending(component: "default.metallib")
        guard FileManager.default.fileExists(atPath: library.path) else {
            throw StageAAdapterRequestError.invalid
        }
        GPU.metallib = library
        Memory.cacheLimit = 256 * 1024 * 1024
        Memory.peakMemory = 0
        try appendMemory(stage: "before_load")
        let telemetry = DispatchSource.makeTimerSource(queue: DispatchQueue(label: "aegis.memory.telemetry"))
        telemetry.schedule(deadline: .now() + 1, repeating: 1)
        telemetry.setEventHandler {
            do { try appendMemory(stage: "sample") } catch { exit(5) }
        }
        telemetry.resume()
        defer { telemetry.cancel() }

        let container = try await VLMModelFactory.shared.loadContainer(
            from: modelRoot, using: LocalTokenizerLoader())
        try appendMemory(stage: "after_load")
        // The pinned loader verifies all parameters and materializes model state.
        try await container.perform { _ in
            try writeMetrics()
            try FileHandle.standardOutput.write(contentsOf: Data("local_qwen_model_load_pass\n".utf8))
        }
    }

    static func appendMemory(stage: String) throws {
        guard let tmp = ProcessInfo.processInfo.environment["TMPDIR"],
              tmp.hasPrefix("/Volumes/T7/aegis-360-items/") else {
            throw StageAAdapterRequestError.invalid
        }
        let path = URL(fileURLWithPath: tmp, isDirectory: true)
            .deletingLastPathComponent().appending(component: "memory-progress.jsonl")
        var bytes = try JSONSerialization.data(withJSONObject: [
            "stage": stage, "uptime_seconds": ProcessInfo.processInfo.systemUptime,
            "active_bytes": Memory.activeMemory, "cache_bytes": Memory.cacheMemory,
            "peak_active_bytes": Memory.peakMemory, "cache_limit_bytes": Memory.cacheLimit,
        ], options: [.sortedKeys])
        bytes.append(10)
        let fd = open(path.path, O_WRONLY | O_CREAT | O_APPEND | O_NOFOLLOW, 0o600)
        guard fd >= 0 else { throw StageAAdapterRequestError.invalid }
        defer { close(fd) }
        try bytes.withUnsafeBytes { buffer in
            guard let base = buffer.baseAddress,
                  Darwin.write(fd, base, buffer.count) == buffer.count else {
                throw StageAAdapterRequestError.invalid
            }
        }
    }

    static func writeMetrics() throws {
        guard let temporary = ProcessInfo.processInfo.environment["TMPDIR"],
              temporary.hasPrefix("/Volumes/T7/aegis-360-items/") else {
            throw StageAAdapterRequestError.invalid
        }
        let path = URL(fileURLWithPath: temporary, isDirectory: true)
            .deletingLastPathComponent()
            .appending(component: "stage-a-guided-metrics.json")
        let data = try JSONSerialization.data(withJSONObject: [
            "schema_version": "aegis360.stage-a-guided-mlx-memory.v1",
            "peak_active_bytes": Memory.peakMemory,
            "final_active_bytes": Memory.activeMemory,
            "final_cache_bytes": Memory.cacheMemory,
        ], options: [.sortedKeys])
        try writeExclusive(data, to: path)
    }

    static func writeExclusive(_ data: Data, to path: URL) throws {
        let fd = open(path.path, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0o600)
        guard fd >= 0 else { throw StageAAdapterRequestError.invalid }
        defer { close(fd) }
        try data.withUnsafeBytes { buffer in
            guard let base = buffer.baseAddress else { return }
            var offset = 0
            while offset < buffer.count {
                let count = Darwin.write(fd, base.advanced(by: offset), buffer.count - offset)
                guard count > 0 else { throw StageAAdapterRequestError.invalid }
                offset += count
            }
        }
        guard fsync(fd) == 0 else { throw StageAAdapterRequestError.invalid }
    }
}

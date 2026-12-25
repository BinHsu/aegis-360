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
struct StageAQwenRepairedAdapterMain {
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
        let cwd = URL(fileURLWithPath: FileManager.default.currentDirectoryPath,
                      isDirectory: true)
        let media = try StageAResolvedMedia.resolve(request, cwd: cwd)
        let promptRoot = URL(fileURLWithPath: request.promptRoot, isDirectory: true)
        let modelRoot = URL(fileURLWithPath: request.modelRoot, isDirectory: true)
        let prompt = try String(contentsOf:
            promptRoot.appending(component: "prompt.txt"), encoding: .utf8)
        let schema = try String(contentsOf:
            promptRoot.appending(component: "raw-observation-schema.json"), encoding: .utf8)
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
        // Preserve all six chronological rows; never collapse to the center pair.
        try appendMemory(stage: "after_load")
        let images: [UserInput.Image] = media.map { .ciImage(CIImage(cgImage: $0)) }
        let imageHashes = try request.mediaPaths.map { path in
            let data = try Data(contentsOf: cwd.appending(path: path))
            return SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        }
        let roles = ["early_far", "early_near", "transition_before",
                     "transition_after", "late_near", "late_far"]
        var parts: [[String: String]] = [["type": "text", "text": "Inspect the six ordered rows."]]
        for (index, role) in roles.enumerated() {
            parts.append(["type": "text", "text": "row_number: \(index + 1), row_role: \(role)"])
            parts.append(["type": "image"])
        }
        let imageCount = images.count
        let input = UserInput(messages: [
            ["role": "system", "content": prompt],
            ["role": "user", "content": parts],
        ], images: images)
        let prepared = try await container.prepare(input: input)
        let config = try JSONSerialization.jsonObject(with:
            Data(contentsOf: modelRoot.appending(component: "config.json"))) as? [String: Any]
        guard let imageToken = config?["image_token_id"] as? Int,
              let vision = config?["vision_config"] as? [String: Any],
              let merge = vision["spatial_merge_size"] as? Int, merge > 0,
              imageCount == 6, imageHashes.count == 6,
              let grids = prepared.image?.frames, grids.count == 6,
              prepared.video == nil, prepared.audio == nil else {
            throw StageAAdapterRequestError.invalid
        }
        let tokens = prepared.text.tokens.asArray(Int32.self)
        let perImageTokens = grids.map { $0.product / (merge * merge) }
        let visualTokens = tokens.filter { Int($0) == imageToken }.count
        guard grids.allSatisfy({ $0.t > 0 && $0.h > 0 && $0.w > 0 &&
                  $0.product % (merge * merge) == 0 }),
              perImageTokens.allSatisfy({ $0 > 0 }),
              visualTokens == perImageTokens.reduce(0, +),
              let receiptTemporary = ProcessInfo.processInfo.environment["TMPDIR"],
              receiptTemporary.hasPrefix("/Volumes/T7/aegis-360-items/") else {
            throw StageAAdapterRequestError.invalid
        }
        let receipt = try JSONSerialization.data(withJSONObject: [
            "schema_version": "aegis360.stage-a-six-row-input-receipt.v1",
            "image_count": imageCount, "image_sha256s": imageHashes,
            "image_grids_thw": grids.map { [$0.t, $0.h, $0.w] },
            "per_image_visual_tokens": perImageTokens,
            "visual_token_count": visualTokens, "input_token_count": tokens.count,
            "pixel_tensor_shape": prepared.image!.pixels.shape,
            "image_token_id": imageToken, "spatial_merge_size": merge,
        ], options: [.sortedKeys])
        try writeExclusive(receipt, to: URL(fileURLWithPath: receiptTemporary, isDirectory: true)
            .deletingLastPathComponent().appending(component: "input-receipt.json"))
        let decoded: String = await container.perform { context in
            context.tokenizer.decode(tokenIds: tokens.map(Int.init), skipSpecialTokens: false)
        }
        var expected = "<|im_start|>system\n" + prompt + "<|im_end|>\n<|im_start|>user\nInspect the six ordered rows."
        for (index, role) in roles.enumerated() {
            expected += "row_number: \(index + 1), row_role: \(role)<|vision_start|>"
            expected += String(repeating: "<|image_pad|>", count: perImageTokens[index])
            expected += "<|vision_end|>"
        }
        expected += "<|im_end|>\n<|im_start|>assistant\n"
        guard decoded == expected else { throw StageAAdapterRequestError.invalid }
        let roleReceipt = try JSONSerialization.data(withJSONObject: [
            "schema_version": "aegis360.row-role-receipt.v1",
            "decoded_prompt": decoded, "roles": roles, "image_sha256s": imageHashes,
        ], options: [.sortedKeys])
        try writeExclusive(roleReceipt, to: URL(fileURLWithPath: receiptTemporary, isDirectory: true)
            .deletingLastPathComponent().appending(component: "row-role-receipt.json"))
        try appendMemory(stage: "after_prepare")
        let trace = GuidedGenerationDiagnosticSink()
        let output: String = try await container.perform(nonSendable: prepared) {
            context, prepared in
            let vocab = TokenizerVocabExtractor.extractForGrammar(from: context.tokenizer)
            guard let eos = context.tokenizer.eosTokenId else {
                throw StageAAdapterRequestError.invalid
            }
            let grammarTokenizer = try GrammarTokenizer(
                vocab: vocab.vocab, vocabType: vocab.vocabType, eosTokenId: Int32(eos))
            let constraint = try GrammarConstraint(
                tokenizer: grammarTokenizer, jsonSchema: try StageAObservationGrammar.compile(schema),
                fastForward: true, hostTokenizer: context.tokenizer)
            var text = ""
            try GuidedGenerationDiagnosticSink.$current.withValue(trace) {
            try GuidedGenerationLoop.run(
                input: prepared, context: context, constraint: constraint,
                maxTokens: 512, vocabSize: grammarTokenizer.vocabSize
            ) { delta in
                text += delta
                return text.utf8.count <= 65_536
            }
            }
            return text
        }
        guard !output.isEmpty, output.utf8.count <= 65_536,
              let bytes = output.data(using: .utf8) else {
            throw StageAAdapterRequestError.invalid
        }
        try appendMemory(stage: "after_generate")
        try writeMetrics()
        let traceData = try JSONSerialization.data(withJSONObject: [
            "schema_version": "aegis360.stage-a-guided-choice-trace.v1",
            "choices": trace.choiceRecords], options: [.sortedKeys])
        guard let temporary = ProcessInfo.processInfo.environment["TMPDIR"],
              temporary.hasPrefix("/Volumes/T7/aegis-360-items/") else {
            throw StageAAdapterRequestError.invalid
        }
        let tracePath = URL(fileURLWithPath: temporary, isDirectory: true)
            .deletingLastPathComponent().appending(component: "choice-trace.json")
        try writeExclusive(traceData, to: tracePath)
        try FileHandle.standardOutput.write(contentsOf: bytes)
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

import CoreImage
import CryptoKit
import Foundation
import ImageIO
import MLX
import MLXVLM

@main
struct StageAPixelParityMain {
    struct Spec: Decodable {
        let request_path: String
        let bundle_root: String
        let gray_path: String
        let output_root: String
    }
    static func main() async throws {
        guard CommandLine.arguments.count == 2 else { throw StageAResolvedMediaError.invalid }
        let spec = try JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
        guard spec.output_root.hasPrefix("/Volumes/T7/aegis-360-items/build/stage-a-pixel-parity-v1/") else {
            throw StageAResolvedMediaError.invalid
        }
        let request = try StageAAdapterRequest.parse(Data(contentsOf: URL(fileURLWithPath: spec.request_path)))
        var images = try StageAResolvedMedia.resolve(request, cwd: URL(fileURLWithPath: spec.bundle_root))
        guard let graySource = CGImageSourceCreateWithURL(URL(fileURLWithPath: spec.gray_path) as CFURL, nil),
              let gray = CGImageSourceCreateImageAtIndex(graySource, 0, nil),
              gray.width == 960, gray.height == 540 else { throw StageAResolvedMediaError.invalid }
        images.append(gray)
        let runtime = URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent()
        GPU.metallib = runtime.appending(component: "default.metallib")
        Memory.cacheLimit = 256 * 1024 * 1024
        Memory.peakMemory = 0
        let model = URL(fileURLWithPath: request.modelRoot)
        let config = try JSONDecoder().decode(Qwen3VLProcessorConfiguration.self, from: Data(contentsOf: model.appending(component: "preprocessor_config.json")))
        let tokenizer = try await LocalTokenizerLoader().load(from: model)
        let processor = Qwen3VLProcessor(config, tokenizer: tokenizer)
        var rows: [[String: Any]] = []
        for (index, image) in images.enumerated() {
            try autoreleasepool {
                let (pixels, grid) = try processor.preprocess(images: [CIImage(cgImage: image)], processing: nil)
                let values = pixels.asArray(Float.self)
                let bytes = values.withUnsafeBytes { Data($0) }
                let name = String(format: "row-%02d.f32", index + 1)
                try bytes.write(to: URL(fileURLWithPath: spec.output_root).appending(component: name), options: [.withoutOverwriting])
                rows.append(["index": index + 1, "file": name, "shape": pixels.shape,
                             "grid": [grid.t, grid.h, grid.w], "bytes": bytes.count,
                             "sha256": SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()])
            }
        }
        var output = try JSONSerialization.data(withJSONObject: ["rows": rows, "mlx_peak_bytes": Memory.peakMemory,
                                                                "scope": "processor only; no model weights or neural forward"], options: [.sortedKeys])
        output.append(10)
        try FileHandle.standardOutput.write(contentsOf: output)
    }
}

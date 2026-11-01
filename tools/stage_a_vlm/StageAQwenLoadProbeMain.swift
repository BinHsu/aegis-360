import Foundation
import MLX
import MLXVLM

@main
struct StageAQwenLoadProbeMain {
    static func main() async {
        guard CommandLine.arguments.count == 2 else { exit(2) }
        let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
        guard root.path.hasPrefix("/Volumes/T7/aegis-360-items/models/") else { exit(2) }
        let library = URL(fileURLWithPath: CommandLine.arguments[0])
            .deletingLastPathComponent().appending(component: "default.metallib")
        guard FileManager.default.fileExists(atPath: library.path) else { exit(2) }
        GPU.metallib = library
        do {
            _ = try await VLMModelFactory.shared.loadContainer(
                from: root, using: LocalTokenizerLoader())
            print("local_qwen_model_load_pass")
        } catch {
            fputs("local_qwen_model_load_failed: \(error)\n", stderr)
            exit(3)
        }
    }
}

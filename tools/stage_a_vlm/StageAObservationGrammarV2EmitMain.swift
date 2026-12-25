import Foundation

/// Model-free: prints the compiled v2 schema for one local schema file.
@main
struct StageAObservationGrammarV2EmitMain {
    static func main() throws {
        guard CommandLine.arguments.count == 2 else { throw StageAObservationGrammarV2.Failure.unsupportedSchema }
        let original = try String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8)
        print(try StageAObservationGrammarV2.compile(original))
    }
}

import Foundation
import MLXGuidedGeneration
import MLXLMCommon

@main
struct StageAGrammarReplayMain {
    static func main() async throws {
        guard CommandLine.arguments.count == 4 else { throw StageAObservationGrammar.Failure.unsupportedSchema }
        let tokenizer = try await LocalTokenizerLoader().load(from: URL(fileURLWithPath: CommandLine.arguments[1]))
        let original = try String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8)
        let compiled = try StageAObservationGrammar.compile(original)
        let data = try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[3]))
        let cases = try JSONDecoder().decode([ReplayCase].self, from: data)
        let vocabulary = TokenizerVocabExtractor.extractForGrammar(from: tokenizer)
        guard let eos = tokenizer.eosTokenId else { throw StageAObservationGrammar.Failure.unsupportedSchema }
        let grammarTokenizer = try GrammarTokenizer(vocab: vocabulary.vocab, vocabType: vocabulary.vocabType, eosTokenId: Int32(eos))
        var results: [[String: Any]] = []
        for (name, schema) in [("original", original), ("compiled", compiled)] {
            let root = try GrammarConstraint(tokenizer: grammarTokenizer, jsonSchema: schema, fastForward: false, hostTokenizer: tokenizer)
            let initialMask = try root.computeMask().mask
            for item in cases {
                let constraint = root
                let tokens = tokenizer.encode(text: item.text, addSpecialTokens: false) + [eos]
                var accepted = true
                var rejectedAt: Int? = nil
                var committed: Int32 = 0
                var terminated = false
                for (index, token) in tokens.enumerated() {
                    let mask = try constraint.computeMask()
                    let bits = UInt32(bitPattern: mask.mask[token / 32])
                    if bits & (UInt32(1) << UInt32(token % 32)) == 0 {
                        accepted = false; rejectedAt = index; break
                    }
                    terminated = try constraint.commitToken(Int32(token)).isTerminated
                    committed += 1
                }
                if accepted { accepted = terminated }
                results.append(["schema": name, "case": item.name, "accepted": accepted,
                                "rejected_at": rejectedAt as Any? ?? NSNull(), "token_count": tokens.count])
                try root.rollback(committed)
                guard try root.computeMask().mask == initialMask else {
                    throw StageAObservationGrammar.Failure.unsupportedSchema
                }
            }
        }
        var output = try JSONSerialization.data(withJSONObject: ["compiled_schema": compiled, "results": results], options: [.sortedKeys])
        output.append(10)
        try FileHandle.standardOutput.write(contentsOf: output)
    }
    struct ReplayCase: Decodable { let name: String; let text: String }
}

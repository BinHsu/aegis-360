import Foundation
import MLXGuidedGeneration
import MLXLMCommon

@main
struct StageAGrammarFastForwardMain {
    struct ReplayCase: Decodable { let name: String; let text: String }
    static func main() async throws {
        guard CommandLine.arguments.count == 4 else { throw StageAObservationGrammar.Failure.unsupportedSchema }
        let tokenizer = try await LocalTokenizerLoader().load(from: URL(fileURLWithPath: CommandLine.arguments[1]))
        let original = try String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8)
        let compiled = try StageAObservationGrammar.compile(original)
        let cases = try JSONDecoder().decode([ReplayCase].self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[3])))
        let vocabulary = TokenizerVocabExtractor.extractForGrammar(from: tokenizer)
        guard let eos = tokenizer.eosTokenId else { throw StageAObservationGrammar.Failure.unsupportedSchema }
        let grammarTokenizer = try GrammarTokenizer(vocab: vocabulary.vocab, vocabType: vocabulary.vocabType, eosTokenId: Int32(eos))
        var rows: [[String: Any]] = []
        for (schemaName, schema) in [("original", original), ("compiled", compiled)] {
            let root = try GrammarConstraint(tokenizer: grammarTokenizer, jsonSchema: schema, fastForward: true, hostTokenizer: tokenizer)
            let initialMask = try root.computeMask().mask
            for mode in ["ascii", "suffix_bpe"] {
                for item in cases {
                    var emitted: [Int] = []
                    var committed: Int32 = 0
                    var forced = 0
                    var terminated = false
                    var rejected = false
                    var text = ""
                    for _ in 0..<1024 {
                        guard item.text.hasPrefix(text) else { rejected = true; break }
                        let remaining = String(item.text.dropFirst(text.count))
                        let token: Int
                        if remaining.isEmpty { token = eos }
                        else {
                            let piece = mode == "ascii" ? String(remaining.prefix(1)) : remaining
                            guard let next = tokenizer.encode(text: piece, addSpecialTokens: false).first else {
                                throw StageAObservationGrammar.Failure.unsupportedSchema
                            }
                            token = next
                        }
                        let mask = try root.computeMask()
                        if UInt32(bitPattern: mask.mask[token / 32]) & (UInt32(1) << UInt32(token % 32)) == 0 {
                            rejected = true; break
                        }
                        let step = try root.commitToken(Int32(token))
                        committed += Int32(1 + step.tokens.count)
                        forced += step.tokens.count
                        if token != eos { emitted.append(token) }
                        emitted.append(contentsOf: step.tokens.map(Int.init))
                        text = tokenizer.decode(tokenIds: emitted, skipSpecialTokens: false)
                        terminated = step.isTerminated
                        if terminated { break }
                    }
                    let accepted = !rejected && terminated && text == item.text
                    rows.append(["schema": schemaName, "mode": mode, "case": item.name,
                                 "accepted": accepted, "forced_tokens": forced,
                                 "committed_tokens": committed, "terminated": terminated,
                                 "emitted_text": text])
                    try root.rollback(committed)
                    guard try root.computeMask().mask == initialMask else {
                        throw StageAObservationGrammar.Failure.unsupportedSchema
                    }
                }
            }
        }
        var data = try JSONSerialization.data(withJSONObject: ["results": rows, "compiled_schema": compiled], options: [.sortedKeys])
        data.append(10)
        try FileHandle.standardOutput.write(contentsOf: data)
    }
}

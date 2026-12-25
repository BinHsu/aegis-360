import Foundation
import MLXGuidedGeneration
import MLXLMCommon

/// Model-free token replay of the compiled v1 and v2 grammars. Loads a tokenizer only.
@main
struct StageAGrammarReplayV2ContractMain {
    struct ReplayCase: Decodable { let name: String; let contract: String; let text: String }
    struct Plan: Decodable { let cases: [ReplayCase]; let probes: [ReplayCase] }
    enum Failure: Error { case arguments, tokenizer, prefixRejected, rollback }

    static func allowed(_ mask: [Int32], _ token: Int) -> Bool {
        token >= 0 && token / 32 < mask.count
            && UInt32(bitPattern: mask[token / 32]) & (UInt32(1) << UInt32(token % 32)) != 0
    }

    static func main() async throws {
        guard CommandLine.arguments.count == 5 else { throw Failure.arguments }
        let paths = CommandLine.arguments.map { URL(fileURLWithPath: $0) }
        let tokenizer = try await LocalTokenizerLoader().load(from: paths[1])
        let compiled = [
            "v1": try StageAObservationGrammar.compile(String(contentsOf: paths[2], encoding: .utf8)),
            "v2": try StageAObservationGrammarV2.compile(String(contentsOf: paths[3], encoding: .utf8)),
        ]
        let plan = try JSONDecoder().decode(Plan.self, from: Data(contentsOf: paths[4]))
        let vocabulary = TokenizerVocabExtractor.extractForGrammar(from: tokenizer)
        guard let eos = tokenizer.eosTokenId else { throw Failure.tokenizer }
        let grammarTokenizer = try GrammarTokenizer(
            vocab: vocabulary.vocab, vocabType: vocabulary.vocabType, eosTokenId: Int32(eos))
        var results: [[String: Any]] = []
        var probes: [[String: Any]] = []
        var disagreements: [String: Int] = [:]

        for (contract, schema) in compiled.sorted(by: { $0.key < $1.key }) {
            let plain = try GrammarConstraint(tokenizer: grammarTokenizer, jsonSchema: schema)
            let forward = try GrammarConstraint(tokenizer: grammarTokenizer, jsonSchema: schema,
                                                fastForward: true, hostTokenizer: tokenizer)
            let initialMask = try plain.computeMask().mask
            guard try forward.computeMask().mask == initialMask else { throw Failure.rollback }

            for item in plan.cases where item.contract == contract {
                var row: [String: Any] = ["contract": contract, "case": item.name]
                let tokens = tokenizer.encode(text: item.text, addSpecialTokens: false) + [eos]
                var committed: Int32 = 0
                var terminated = false
                var rejectedAt: Any = NSNull()
                var rejectedToken: Any = NSNull()
                for (index, token) in tokens.enumerated() {
                    guard allowed(try plain.computeMask().mask, token) else {
                        rejectedAt = index
                        rejectedToken = tokenizer.decode(tokenIds: [token], skipSpecialTokens: false)
                        break
                    }
                    terminated = try plain.commitToken(Int32(token)).isTerminated
                    committed += 1
                }
                row["accepted"] = terminated && Int(committed) == tokens.count
                row["token_count"] = tokens.count
                row["rejected_at"] = rejectedAt
                row["rejected_token"] = rejectedToken
                try plain.rollback(committed)
                guard try plain.computeMask().mask == initialMask else { throw Failure.rollback }
                try fastForward(item.text, forward, tokenizer, eos, &row)
                guard try forward.computeMask().mask == initialMask else { throw Failure.rollback }
                results.append(row)
            }
            for item in plan.probes where item.contract == contract {
                let tokens = tokenizer.encode(text: item.text, addSpecialTokens: false)
                for token in tokens {
                    guard allowed(try plain.computeMask().mask, token) else { throw Failure.prefixRejected }
                    _ = try plain.commitToken(Int32(token))
                }
                let mask = try plain.computeMask().mask
                let next = (0 ..< mask.count * 32).filter { allowed(mask, $0) }
                probes.append(["contract": contract, "probe": item.name, "allowed_count": next.count,
                               // Free text would allow far more; keep the output bounded.
                               "allowed_tokens": next.prefix(200).map {
                                   tokenizer.decode(tokenIds: [$0], skipSpecialTokens: false) }])
                try plain.rollback(Int32(tokens.count))
                guard try plain.computeMask().mask == initialMask else { throw Failure.rollback }
            }
            disagreements[contract] = forward.fastForwardDisagreementCount
        }
        var output = try JSONSerialization.data(withJSONObject: [
            "compiled_schema": compiled, "results": results, "probes": probes,
            "fast_forward_disagreements": disagreements,
        ], options: [.sortedKeys])
        output.append(10)
        try FileHandle.standardOutput.write(contentsOf: output)
    }

    /// Plays a sampler that wants `text`, letting the engine emit its forced tokens.
    static func fastForward(_ text: String, _ constraint: GrammarConstraint,
                            _ tokenizer: any MLXLMCommon.Tokenizer, _ eos: Int,
                            _ row: inout [String: Any]) throws {
        var emitted: [Int] = []
        var current = ""
        var committed: Int32 = 0
        var forced = 0
        var longest = ""
        var terminated = false
        while !terminated, text.hasPrefix(current) {
            let remaining = String(text.dropFirst(current.count))
            let token = tokenizer.encode(text: remaining, addSpecialTokens: false).first ?? eos
            guard allowed(try constraint.computeMask().mask, token) else { break }
            let step = try constraint.commitToken(Int32(token))
            committed += Int32(1 + step.tokens.count)
            forced += step.tokens.count
            let run = tokenizer.decode(tokenIds: step.tokens.map(Int.init), skipSpecialTokens: false)
            if run.utf8.count > longest.utf8.count { longest = run }
            if token != eos { emitted.append(token) }
            emitted.append(contentsOf: step.tokens.map(Int.init))
            current = tokenizer.decode(tokenIds: emitted, skipSpecialTokens: false)
            terminated = step.isTerminated
        }
        row["fast_forward_accepted"] = terminated && current == text
        row["fast_forward_forced_tokens"] = forced
        row["fast_forward_longest_run"] = longest
        try constraint.rollback(committed)
    }
}

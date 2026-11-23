import CryptoKit
import Foundation

/// A closed compilation of the original schema; never changes the observer contract.
enum StageAObservationGrammar {
    enum Failure: Error { case unsupportedSchema }

    static func compile(_ original: String) throws -> String {
        let data = Data(original.utf8)
        let hash = SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        guard hash == "5f0f34a8fe3000f3ff92a0baae6f88f9e43255094e05d898eca677a36c14f32d",
              let schema = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let fields = schema["required"] as? [String],
              let properties = schema["properties"] as? [String: Any]
        else { throw Failure.unsupportedSchema }
        func json(_ value: Any) throws -> String {
            String(decoding: try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys, .fragmentsAllowed]), as: UTF8.self)
        }
        func branch(abstain: Bool) throws -> String {
            var entries: [String] = []
            for field in fields {
                let property: Any
                if field == "status" {
                    property = ["const": abstain ? "abstain" : "observed"]
                } else if abstain {
                    property = ["const": field == "transition_support" ? "insufficient" : "unclear"]
                } else {
                    guard let originalProperty = properties[field] else { throw Failure.unsupportedSchema }
                    property = originalProperty
                }
                entries.append(try json(field) + ":" + json(property))
            }
            // Preserve the original required-field order, especially status first.
            return "{\"type\":\"object\",\"additionalProperties\":false,\"required\":"
                + (try json(fields)) + ",\"properties\":{" + entries.joined(separator: ",") + "}}"
        }
        return "{\"anyOf\":[" + (try branch(abstain: false)) + "," + (try branch(abstain: true)) + "]}"
    }
}

import CryptoKit
import Foundation

/// A closed compilation of the v2 ten-field schema. Every field is independent:
/// there is no status on the wire and no branch that one token can select.
enum StageAObservationGrammarV2 {
    enum Failure: Error { case unsupportedSchema }

    static func compile(_ original: String) throws -> String {
        let data = Data(original.utf8)
        let hash = SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
        guard hash == "8182673d3437dddfcfd15ad4a0a8e19ffc04b00a0647f6df4361b972391a081e",
              let schema = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let fields = schema["required"] as? [String],
              let properties = schema["properties"] as? [String: Any]
        else { throw Failure.unsupportedSchema }
        func json(_ value: Any) throws -> String {
            String(decoding: try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys, .fragmentsAllowed]), as: UTF8.self)
        }
        // Preserve the required-field order; it is the order the model emits.
        let entries = try fields.map { field in
            guard let property = properties[field] else { throw Failure.unsupportedSchema }
            return try json(field) + ":" + json(property)
        }
        return "{\"type\":\"object\",\"additionalProperties\":false,\"required\":"
            + (try json(fields)) + ",\"properties\":{" + entries.joined(separator: ",") + "}}"
    }
}

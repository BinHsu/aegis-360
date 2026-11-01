# Stage A Qwen center-pair semantic schema v2 (2026-11-02)

## Frozen before model inference

V1 is rejected: its first static output combined `status=abstain` with
non-abstention fields. Pinned xgrammar's JSON Schema converter explicitly
warns that `if` and `then` are unsupported, while it has a `oneOf` visitor.
V2 changes only the closed schema to two disjoint branches: an observed
eleven-field object and the exact canonical eleven-field abstention object.
The prompt, adapter binary, model, center-pair images, validation and class
binder are unchanged. Prompt SHA-256 is
`94e1fc08a4e82770eb18e96fa7db7f38c03967e9c3f29a56815f1408560ee8ff`;
schema SHA-256 is
`18a55ea19628817d09f3f61e85451f1338db1c051aad39876c39c52e9b551cf5`.

The installed grammar probe compiled the new schema, accepted a valid
observed object, rejected a mixed `status=abstain` object, extra field,
truncated object and prose prefix. This is a byte-fallback grammar check,
not a model result. Freeze a new read-only T7 prompt tree. Run static once;
if operationally valid, run palette-step once. Apply exactly V1's resource
limits and semantic predicates. Canonical abstention is an operationally
valid semantic failure. Do not use the six real cases unless both arms pass.

## Result

Both arms ran once with exit zero, valid trace and metrics, no resource stop,
and zero unexecuted invocations. Static finished in 20.221 s with sampled peak
RSS 761,135,104 B and host swap rise 2,259,807,110 B; palette-step finished
in 18.205 s with sampled peak RSS 1,221,935,104 B and swap rise 36,438,016 B.
Thermal state remained nominal. Both returned the exact canonical abstention
object, so both are operationally valid semantic rejections. Raw output
SHA-256 values are `f13d3a4ad09dceb6f0c105d079893962f318259559f6dfcfe492c5a62ce37b50`
and `79a64221953eb7a12ea87c97848ee9a40e33bc883c05bff7a43c0967661b7987`.
The prompt manifest SHA-256 was
`84dde2cbb91ca084c8bf510cc94cc13a26765d3298cfa3e7f3c210bb2b137fe2`.

At the first status value token, `ab` led `obs` in raw and masked scores on
both inputs (static 40 vs 31.625; palette 41.5 vs 36.25); the trace marks
`bias_zone=none`. This localizes the abstention choice to model scoring under
the frozen prompt and two-image representation. It does not prove Qwen cannot
answer simpler semantic questions. The earlier one-field palette screen
passed, while this eleven-field treatment is rejected before real media.

# Stage A Qwen two-image palette sensitivity (2026-11-01)

## Frozen before execution

The first Qwen inference screen uses the owner-acquired, independently
upstream-verified Qwen3-VL 4B MLX 4-bit weights at conversion revision
`552af30c9952c44f1e1a27c7c5810ded58e892bc`, the pinned local
`mlx-swift-lm` 3.32.3 source, two separate ordered center images from the
previously frozen `static` and `palette_step` synthetic bundles, and the
existing guided JSON decoder. The Qwen processor maps each input image
separately, unlike the SmolVLM2 one-image branch. This is synthetic only.

The adapter source SHA-256 is
`97f11823bb1658e471c7401f882d6fbf027885dd52501e3e580523fabeb38806`.
The offline-built ARM64 binary SHA-256 is
`b9241ebabfaf4fe798422d04ed32449d903443bbc59a3fe85e02ed5a63ddc4fa`.
Prompt SHA-256 is
`f53d2344863031ad6dc5a598a5951f13258875a0e6d008fc3d992fced37ee56f`.
The one-field schema SHA-256 is
`65867aaca8d6ea67621ecf3ed365e8d6cb11abdce8a6a29b0eb8383df71256c2`.
The acquired snapshot contains hidden `.gitattributes`, which the closed
asset-tree contract rejects. A separate T7 runtime copy retains exactly the
14 upstream-verified model/runtime files needed by the loader, leaving the
original snapshot intact. Its hash-only model-tree manifest SHA-256 is
`5fc8dd19cb669e115d112c303797cf11e6f4fded07af987d08c4e8772cd0fefb`;
the frozen prompt-tree manifest SHA-256 is
`6c1b51c251ae0b9f5ab8fc56da39a4c301afa33b8419057b6148a2bcec8e451c`.
Legal outputs are `same`, `changed`, `unclear`; expected static is `same`,
expected palette-step is `changed`. Run each once in a fresh T7 directory;
run palette after a semantically wrong but operationally valid static arm,
and stop after an operational failure. Require strict JSON, choice trace and
numeric MLX metrics. Immediately before invocation, rehash the model asset
tree, prompt tree, runtime binary/Metal library and exact input PNGs. Deny
network and restrict writes to the fresh T7 output root. Stop at 120 seconds,
5 GiB swap rise, 8 GiB sampled RSS or serious/critical thermal state.
Before invocation, a synthetic Seatbelt check allowed a write inside its
configured T7 output root and rejected a write to `/private/tmp`.

Passing this screen permits designing a separately frozen Stage A semantic
candidate; it does not establish event accuracy. It does not test objects,
story boundaries, projection artifacts, changing camera angles or natural
footage. The six fresh center cases are still provisional agent labels and
cannot be used for tuning this screen.

## Result

The static arm ran once with all model, prompt, runtime and six PNG hashes
rechecked immediately before launch. It exited 3 after 16.213 seconds with
empty stdout and stderr. No resource stop occurred; peak sampled RSS was
667,795,456 B, swap rise 1,434,326,138 B and peak thermal nominal. Its MLX
metrics sidecar exists (peak active 4,010,997,235 B; final cache
1,996,753,287 B), but the choice trace and JSON output do not. The adapter
writes metrics after generation and before serializing/writing the choice
trace, so this localizes the operational failure to that interval or its
output guard. The exact exception was suppressed by the adapter; cause is
not yet established. The palette arm was not started (one unexecuted case).
This gate supplies no Qwen semantic result and permits no real-media inference.

A separately versioned static-only diagnostic may expose the suppressed
exception text without changing model, input, prompt, schema, decoder or
resource limits. It is failure localization, not a repeat of the gate.
Its adapter source SHA-256 is
`216bdfea9d7344ff881dfd485c08d0c813abc854d4fb051195cd47d9b51ab8e5`;
it adds only `catch` error text and a distinct executable name. Run static
once in a new output root, retain the error, and do not classify it as a
semantic gate result.

## Static-only error localization and v2 preregistration

The separate diagnostic ran once. It also exited 3, with empty stdout, and
reported `NSCocoaErrorDomain Code=513` / `Operation not permitted` while
saving `choice-trace.json` in its T7 output directory. This identifies the
v1 operational failure as the trace write. The v1 adapter used Foundation's
atomic write for that trace; its metrics already used a successful exclusive
POSIX file write under the same sandbox. The diagnostic result is not a
semantic measurement. The original v1 result and files remain untouched.

Before running a successor, freeze v2 with exactly one operational change:
write the trace by the same exclusive `open`/write/`fsync` routine used for
metrics, without changing inputs, prompt, model, decoder, or resource limits.
The new source is `StageAQwenPairAdapterV2Main.swift`, SHA-256
`ce082cd36e3595d514a9481a1c89e547f95b5b910e5636d16c48ec1957911354`.
Build to a new T7 directory and run static once in a new result root; only
if it is operationally valid, run palette-step once. The same `same`/`changed`
expected values apply. Treat a resource or output failure as operational,
not a semantic answer. Retain v1 as a failed attempt, not a repeated trial.

## V2 observed result

Offline build passed; v2 binary SHA-256 is
`c970e593487e15c0f4fcb6ca2e5354fb5b887b29f02d8d300f5cb1f3ac295434`.
The one-shot static run returned exactly `{"palette_relation":"same"}` in
14.187 s, with a valid trace and metrics, sampled peak RSS 769,753,088 B,
swap rise 480,772,096 B and nominal thermal state. The one-shot palette-step
run returned exactly `{"palette_relation":"changed"}` in 12.172 s,
with a valid trace and metrics, sampled peak RSS 1,502,478,336 B, swap rise
212,147,896 B and nominal thermal state. Neither resource stop fired and
neither invocation was unexecuted. The three changed frames had a different
PNG SHA-256 from the first three; static's six PNG hashes were identical.
Both arm results are `sensitivity_pass` against the frozen expectations.
Run records are under T7 `build/stage-a-qwen-palette-pair-results-v2/`.
Sampled RSS omits GPU and other shared memory, and swap rise is host-wide.

This establishes a bounded synthetic visual-change sensitivity and a working
two-image Qwen inference path. It does not establish story/event labels,
artifact detection, real-video accuracy or Stage B eligibility. The next
candidate must freeze its multi-field schema, packet representation, scoring
and abstention rule before any of the six new provisional real-media cases.

Later audit: the one-field choice-trace sidecars contain zero `choices`
entries. Their structural sidecar check passed, but no token rankings were
measured. The emitted JSON and bounded sensitivity classifications stand.

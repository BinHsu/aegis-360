# Stage A Qwen cross-view exposed story diagnostic (2026-11-02)

## Frozen before inference

The fresh six-case holdout contains no story-positive center. Before looking
for another holdout, test the already exposed, independently cross-reviewed
Old Ghost Road hut-interior to exterior-deck center (`case-03` of the prior
successor review) as a **diagnostic only**. The older two-image Qwen bundle is
already frozen under T7 `build/stage-a-qwen-narrow-pilot-input-v1/case-03/`.
Its `result.json` and `request.json` SHA-256 values are respectively
`ba3c2f687c81070c77b02275d7f898be09b1a632b7f5ee28d0f726a791e5cd0a`
and `5e6f5b0389b832dc7e20401832a60459f0f480769f0d67878ee0cc5da3443511`.
That center was locally and independently Grok-labeled `story_change` before
the current cross-view prompt was developed, but it is exposed to prompt
development and cannot be a fresh acceptance case.

Invoke the unchanged cross-view relation prompt, Qwen model, adapter and
resource/sandbox limits once on this before/after bundle. Require an
operationally valid one-field JSON `{"center_relation":"changed"}` for
this known positive. An `unclear`, `same` or operational failure rejects the
current candidate's demonstrated story-positive sensitivity; no prompt
tuning or repeat on this case is allowed. The artifact question is outside
this bounded diagnostic. Raw output goes to a new T7 result tree and will
be audited before any conclusion.

## Result

The one offline invocation completed in 14.144 s with exit zero, strict
one-field JSON `{"center_relation":"changed"}`, numeric metrics, no resource
stop and no skipped request. Output SHA-256 is
`a48a81553b254bb23a93ffc7860cf1018f75807e2457655ab56dabd4f3b445b6`.
The input repeated only the two frozen center images, whose SHA-256 values
are `9e0a9300d1aa4e40bb76d33e48323cd83220c5516f575df5dda8ff4b45402f22`
and `31e2e0d841815ac2660eb4b2cb83eb5cbc149ae65b8a56f7db65cdc5240ea81f`.
Peak sampled RSS was 724,877,312 B, swap rise 1,825,046,528 B, thermal
nominal. The raw result is under T7
`build/stage-a-qwen-crossview-exposed-story-v1/`.
The independent raw-output rehash and strict JSON check pass. The trace has
zero choice entries, so this result supports no token-ranking claim.

This passes **one exposed real story-positive diagnostic**. It does not
establish fresh positive accuracy, class balance or Stage A acceptance.

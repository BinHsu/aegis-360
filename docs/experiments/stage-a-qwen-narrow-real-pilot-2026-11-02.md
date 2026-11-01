# Stage A Qwen narrow six-case provisional pilot (2026-11-02)

## Frozen before real-media inference

Two independent one-field Qwen questions passed bounded synthetic controls.
Use exactly the six previously frozen sampled-frame review cases, in case-ID
order, with only their immediate `before` and `after` 2×2 cardinal-view PNGs
seen by Qwen. Source PNGs are 640×360; create separate 960×540 copies with
Pillow 12.2.0 Lanczos resizing to satisfy the existing adapter contract.
Retain all six ordered row slots, with the same before copy in rows 1–3 and
the same after copy in rows 4–6. Do not expose source/time, labels, far
context or reviewer text to either model request. Preserve the original
36-PNG snapshot unchanged and record source/copy hashes. The input cannot
claim full-video or audio coverage.

For each case, invoke the frozen center-relation and capture-artifact prompts
separately, once per question, in fresh T7 output directories. Use the pinned
model and adapter, tree/hash preflights, network-denied sandbox, output-write
confinement, 120-second, 5-GiB swap, 8-GiB sampled RSS and thermal stops.
Strict one-field JSON, trace and metrics are required. Apply only
`aegis360.stage_a_qwen_narrow_binder.bind_narrow_center`: artifact `present`
takes priority, any `unclear` abstains, else relation `changed` means
`story_change` and `same` means `no_semantic_change`. Invalid/failed requests
are operational failures, never guessed classes.

The six existing local/Grok provisional center judgments agree: case-03 is
`story_change`; cases 01, 02, 04, 05 and 06 are `no_semantic_change`.
These are agent judgments, not owner/human ground truth. An exact six-case
match with no abstention/operational failure permits a second serial repeat
with byte-identical output required; anything else rejects this treatment as
a provisional pilot. No artifact positive exists in the six cases, so that
class is untested on real media. Even a full provisional match does not by
itself open Stage B: independent human center labels and an artifact-positive
scope decision remain separate acceptance facts. Do not tune these prompts
on the six results.

## Result

Pending.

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

The six resized input bundles passed independent source/copy SHA-256 checks
and 960×540 PNG validation. Case 01 and case 03 center pairs were visually
inspected after resizing; case 04 and case 06 mismatches were also inspected
after execution. The snapshot manifest SHA-256 was
`668b42468df47e790a0cdaf9a1ee0362645310fe7a1b452b09f9cabce4e3ad95`.
The original source snapshot was not edited.

The first serial series completed all 12 offline requests, two per case.
Each exited zero with strict one-field JSON, numeric metrics, nominal thermal,
no resource stop and zero unexecuted invocations. The independent T7 audit
rehashes saved outputs, matches six input manifests, checks request state,
metrics and trace sidecar shape, and applies the frozen binder. Its aggregate
SHA-256 is `a708273edcef625e8fe5101b3a8e5f6adf8f0ded40d52e6f160ae5f3ae7b3282`.

| Case | Relation | Artifact | Bound class | Provisional class | Match |
| --- | --- | --- | --- | --- | --- |
| 01 | changed | absent | story_change | no_semantic_change | no |
| 02 | same | absent | no_semantic_change | no_semantic_change | yes |
| 03 | changed | absent | story_change | story_change | yes |
| 04 | changed | absent | story_change | no_semantic_change | no |
| 05 | same | absent | no_semantic_change | no_semantic_change | yes |
| 06 | changed | absent | story_change | no_semantic_change | no |

The treatment matched 3/6 provisional labels and is rejected under the
frozen criterion. The second serial repeat is not run (12 planned repeat
invocations unexecuted by protocol). Case 01's course view turns sharply,
case 04's dirt track/sky orientation changes and people enter the composite,
and case 06 remains the same ski run/lift despite small viewpoint motion.
These are measured center-pair visual observations, not a causal proof of
why the model chose `changed`. The artifact answer was `absent` on all six;
real artifact positives remain untested. No Stage B authority follows.

The choice-trace files are structurally present but contain zero `choices`
entries for these one-field schemas. The field-specific diagnostic sink did
not capture their token rankings. This does not alter the emitted JSON or
frozen acceptance predicate, but no token-score or grammar-bias explanation
can be claimed from these runs. Earlier narrow synthetic records used
"valid trace" to mean sidecar shape; that phrase does not mean nonempty
choice evidence. All raw media and outputs remain under T7
`build/stage-a-qwen-narrow-pilot-input-v1/` and
`build/stage-a-qwen-narrow-pilot-results-v1/`.

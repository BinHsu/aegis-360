# Stage A Qwen cross-view six-case negative pilot (2026-11-02)

## Frozen before Qwen inference

The separately frozen cross-view Qwen prompt passed static, palette,
view-permutation and drawn scene-change synthetic controls. A new six-case
source-diverse sampled-frame set was selected outside all exposed ±30-second
neighborhoods and rendered before this model run. Its 36-PNG snapshot
manifest SHA-256 is
`b42d3ac43755045546547c2ded73d0cf1ce53856e18c94c28fbdef1760bbea7c`.
All 36 PNGs and two text files passed file/hash/mode audit. All six QA sheets
and center pairs were visually inspected; local provisional judgments were
frozen on T7 before inference: six `no_semantic_change`. No independent Grok
or human adjudication has occurred. This is an all-negative pilot, so it
cannot test real story or artifact positives or open Stage B.

For each case, copy only `before` and `after` 640×360 cardinal composites
to separate 960×540 Pillow 12.2.0 Lanczos files in an isolated T7 input
bundle, repeating before in rows 1–3 and after in rows 4–6. Keep the
source/time key, far context and provisional labels outside both model
requests. Invoke the frozen cross-view relation prompt and the frozen
one-field artifact prompt separately in case order, once each. Keep the
pinned model/adapter, closed tree/hash checks, strict JSON and metrics,
network denial, T7 write confinement, 120-second/5-GiB swap/8-GiB sampled
RSS/thermal stops. Bind with the already frozen two-question class rule.

First-series criterion: all 12 requests operationally valid and all six
bound classes agree with the frozen local provisional no-change judgments.
If so, run one second serial series and require byte-identical output per
question/case. Any first-series mismatch rejects this treatment as a
provisional negative pilot and skips the second series. External independent
review is useful only after this local model screen survives; it requires
its own concrete send authorization and may disagree with the local labels.
No prompt tuning on these six cases is permitted.

## Result

Six resized input bundles passed independent source/copy SHA-256 and 960×540
PNG validation. Two representative resized frames were visually checked.
The first serial series completed 12/12 offline requests with valid strict
one-field JSON, numeric metrics, no resource stop and no skipped invocation.
The independent aggregate audit rehashed inputs/outputs and applied the
frozen binder: all six yielded relation `same`, artifact `absent` and bound
`no_semantic_change`, matching 6/6 local provisional judgments. First
aggregate SHA-256 is
`e4db42f7bc9124f25f2aa004953663d5be1036aebb5e6cda35fdf5d4fe099f7e`.

The predeclared second series then completed another 12/12 valid requests.
An independent repeat audit confirmed every one of the 12 stdout payloads
byte-identical to its first-series counterpart, with unchanged bound classes.
Repeat aggregate SHA-256 is
`fa0aa4c11a99f8379e19a01cde538897683020c8afa387011e27ee81a2defc2a`.
Across 24 requests, maximum sampled RSS was 1,896,103,936 B, maximum
host swap rise per invocation 765,984,768 B, maximum invocation time
23.171 s, and peak thermal states were nominal or fair. Sum of per-request
elapsed times was 361.646 s; this is not a full end-to-end throughput
benchmark. One-field trace sidecars are structurally present but have zero
choice entries and do not support token-ranking claims.

This is a reproducible **negative-only provisional pilot**, not Stage A
acceptance. No real story-change or capture-artifact positive was tested,
and the six local labels have not had independent Grok or human review.
The later independent Grok review agreed on all six negatives; Claude agreed
on five and abstained on case 04. See
`stage-a-crossview-independent-review-2026-11-02.md`. Input
bundles and raw results remain under T7
`build/stage-a-qwen-crossview-pilot-input-v1/` and
`build/stage-a-qwen-crossview-pilot-results-v1/`.

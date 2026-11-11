# Visual-scene packet replication v1 — 2026-11-11

Frozen before packet rendering or model inference. Use existing verified NBL
and Anitkabir originals; no acquisition. Four new central pairs: NBL 38.0 and
130.0 s, Anitkabir 91.0 and 115.0 s. These were selected from previously seen
coarse timelines to include candidate transitions and stable controls. They
are fresh packet diagnostics on familiar sources, not unseen-source holdout.
Use six rows at -15,-5,-2,+2,+5,+15 seconds, 960x540, established cardinal
geometry. A four-second interval is deliberate for dissolves; results cannot
establish a precise ±0.25-second boundary. Context never replaces unreadable
central images. Label immediate visual setting, excluding activity/chapter.
Freeze local labels before independent review; never expose expected labels
to the reviewer or Qwen. Exclude unresolved centers with counts. No Qwen call
until labels are independently resolved. No new prompt tuning on these pairs.

## Must still work after this change

- Existing prompt development controls stay preserved and audited.
- No production code, chapter map, planner, rendering or source files change.
- Before/after row order and unchanged native input geometry are rehashed.
- Network denial and resource limits remain the existing local runner's policy.
- Other machines, exact event timing and population accuracy remain unverified.

## Prepared state

24 cardinal mosaics rendered with source hashes checked before/after. Main-agent
inspection of the eight central images labels cases 01/03 changed and 02/04 same:
pool deck to underwater; same underwater equipment; stone hall to open plaza;
same courtyard. Labels frozen locally before any reviewer/Qwen request.

The four-request Cursor Grok 4.7 High batch completed under code 152. It contains
16 PNGs (11,053,635 bytes total) and one shared visual-setting rubric, no labels
or repository files. Exact batch hash:
`d8e26813eecf1c5388fa32bfd851931967194b0414077bac6cc18c3bfdca0c85`.
Local manifest: `.task-ledger/visual-scene-replication-review-v1/batch.json`.
Code 152 is consumed by this completed batch; code 486 covered only the earlier
Claude text-only request. Neither code authorizes a different outbound payload.

## Execution policy

Code 152 authorized the exact four-review batch. Before local inference, all
four reviews must be operationally valid and agree with the frozen labels.
Then run the unchanged visual-scene prompt once per case in numeric order,
followed by one repeat per case. Keep all disagreements; no tuning/retry.
Eight scheduled native calls, strict JSON, unchanged offline enforcement and
resource abort limits. These results do not establish sustained performance.

## Independent review result

All four exact code-152 requests completed on the requested Cursor Grok route,
with end_turn and no tool use. Labels agree 4/4: changed, same, changed, same.
The reviewer identifies dry pool deck versus submerged surroundings, stable
underwater equipment, enclosed hall versus open plaza, and stable courtyard.
Its case-03 phrase "across all four tiles" overstates the before image: the
doorway also exposes exterior. The visible enclosing walls/floor and later open
plaza support the label without relying on that overstatement. Main-agent
judgment accepts the label, not every phrase of the rationale.

Retained review receipts and exact request manifests are under the external
replication root's `review/`. Anonymous native input manifest SHA-256:
`97060cec11007fe7bdfdd7715a64e0933309bad8440feb572ff7c0ed5651e373`.

## Native result and decision

| Case | Local/Grok label | Qwen first | Qwen repeat | Byte-identical |
|---|---|---|---|---|
| NBL 38.0, dry pool deck to underwater | changed | changed | changed | yes |
| NBL 130.0, underwater equipment | same | same | same | yes |
| Anitkabir 91.0, interior to exterior | changed | changed | changed | yes |
| Anitkabir 115.0, courtyard | same | same | same | yes |

Eight of eight operationally valid invocations match; zero unexecuted and zero
unresolved labels. The frozen prompt was unchanged. The read-only audit verifies
review receipts, batch/labels/input manifest hashes, image order/content, strict
JSON, model/prompt identity, output hashes and metrics/trace structure. A controlled
mocked row-03 image hash failed with `native images`; originals were untouched.
Original development audit still passes 10/10. Two existing auto-directed slice
tests passed, zero skipped. No production code changed.

Decision: this bounded within-source visual-setting replication passes. It
supports the separated visual-scene construct beyond the original exposed
exterior/interior example; it does not establish unseen-source generalization,
artifact detection, chapter decisions or Stage A acceptance. Sampled expert
agreement is not human ground truth.

## Resource observation and limits

Host: Mac16,12, arm64, 16 GiB, macOS 27.2; reference M4 MacBook Air.
Model-manifest SHA-256: `5fc8dd19cb669e115d112c303797cf11e6f4fded07af987d08c4e8772cd0fefb`.
Prompt-manifest SHA-256: `eb2b37b7e439cca293e778d1090d64033e920fd159cfd467478a1d04dbda8738`.
Six 960x540 RGB cardinal mosaics per case; fixed offsets stated above, no temporal
interpolation in inference. No renderer/FFmpeg throughput is measured here.
Retained native results include executable/metallib hashes; `host.json` records
the operating system and host-wide swap before/after.

Calls took 12.112–14.144 seconds each; sampled process RSS peaked at
2,774,450,176 bytes. This is not total unified memory or a sustained benchmark.
Thermal state stayed nominal. First two calls observed system swap rises of
1,555,038,208 and 71,890,371 bytes; remaining six observed zero rise. Host swap
was already 5228.69 MiB before inference and reached 6716.25 MiB afterwards.
The measurement confirms a nonempty starting swap condition and further host
pressure; it cannot attribute the increase exclusively to Qwen or another app.
The 5 GiB emergency rise limit was not reached. No no-swap claim is accepted.

Natural occlusion, activity-only changes, room-to-room transfer, fresh artifact
positives, unseen-source replication and sustained memory behavior remain
unverified. All jobs completed; no reviewer or local inference remains active.

## Reproduction audit

Run `python3 scripts/audit_stage_a_visual_scene_replication.py` to inspect the
retained evidence. Preparation and native wrappers are one-shot and refuse
existing outputs; do not rerun consumed work. Raw evidence is under
`build/stage-a-visual-scene-replication-v1/` relative to AEGIS_DATA_DIR.

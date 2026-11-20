# Qwen exact-row-role diagnostic

## Question and frozen treatment

Does explicitly representing the existing six public temporal roles prevent
categorical no-change collapse while a fresh unchanged setting remains stable?
This tests sufficiency for these drawings, not causal attention or Stage A.
The reasoned code-186 ruling is recorded in
`stage-a-row-role-adjudication-2026-11-19.md`.

New independent adapter: original system prompt/schema/binder, model weights,
precision, deterministic guided decoding, six-image processor and 256-MiB free
cache target unchanged. The user message begins with the unchanged sentence,
then alternates `row_number: N, row_role: ROLE` and that image, using the exact
six validated public role names. No new narrative or target-class instruction.
The raw structured message API preserves this ordering; decoded prepared tokens
must match the full expected system/user/vision-block/assistant sequence before
generation. A separate receipt retains the decoded text and image identities.

Fresh static and scene images use the same foreground desk, stationary anonymous
silhouette, horizon and palette. Only the background changes: shelves versus
trees. A byte comparison proves the foreground region is identical in every
tile; main-agent visual inspection confirms a legible changed background and
unchanged foreground. This is synthetic evidence, not independent human labels.

Static expected fields: observed status and both coherences, same activity,
setting and participant configuration, all nuisances absent. Transition support
is not gated. Class must be no_semantic_change. Scene changes only setting to
changed and transition support to supports; class must be story_change.
Fields and hashes are frozen before inference in the controls manifest.

Schedule: five real restricted native probes, then static first/repeat, scene
first/repeat. Every prediction uses a fresh process, serially. Stop on any
field/class miss, different repeat bytes, invalid receipt, failed confinement,
120-second native wall, 8-GiB sampled RSS, 5-GiB host swap rise, or serious/critical
thermal state. Preserve all failed outputs. Do not retune on this control set.

## Must still work after this change

- Six ordered image hashes/grids/token counts: existing receipt plus new exact
  decoded token sequence; tests reject omitted, swapped and miscounted blocks.
- Original prompt/schema/binder: source hashes and exact decoded system prefix.
- Actual native allowed/denied read, network, scratch and environment probes;
  process-group cleanup and retained identity postchecks for every call.
- Original resource limits, memory telemetry and required final metrics.
- Old runtime/control artifacts and their failed outcomes remain unchanged.
- No production planner/render changes; existing semantics and planner tests.

Nineteen focused tests pass with zero skips. This includes existing receipt,
semantics, narrow-binder and planner tests and four role-receipt/field checks.
It does not prove model runtime behavior before the native calls.

## Limits and continuation

Even four passing diagnostic calls do not pass the full prerequisite. Strong
viewpoint, artifact, palette and unreadable controls must pass twice with the
same frozen adapter; activity-change control is added only with a justified
construction. Then the original smoke and twelve scored calls remain mandatory.
Natural-image accuracy, temporal attention, general absence of role-word bias,
activity detection, other-machine behavior and sustained resource performance
are unverified. No model acquisition or video-input change is part of this step.

## Build and input freeze

Initial build failed on Swift sending ownership: image count was read after
transferring UserInput to the model container. Capturing the integer count before
transfer fixed the compile error; the failed log is preserved and the 7.53-second
incremental build succeeded. This occurred before candidate freeze/inference.
Binary SHA-256: `15560997235542649d32d8481526cb50d253248b03d9f6d00c40b418b57f54b8`.
Freeze: `stage-a-qwen-row-role-freeze-v1.json`, SHA-256
`d793b5ac3b35961dde4cae01cf8394e5f49b61809b6beb1fda1109cafba285dc`.
Control manifest SHA-256:
`a2e6ac8cb9696986f5a3a1266155e721574df8956e2b5a15eedce7c5e935f912`.
Runtime and media products remain under approved external build storage.

## Result: nuisance-field rejection

All five actual native probes passed. Three diagnostic calls completed; the
fourth (scene repeat) was skipped after the first positive failed. Static first
and repeat pass with byte-identical no_semantic_change (57.804/54.965 seconds).
Scene first completes in 55.792 seconds, with setting changed and transition
supports but viewpoint and foreground present, so original binder correctly
returns abstain instead of the frozen story_change. Candidate rejected.

Every actual decoded-token receipt matches the full expected message exactly:
six ordered role/image blocks, 3060 visual tokens, 3526 total tokens and six
[1,34,60] grids. All calls have cleanup/postchecks and complete memory telemetry.
MLX peak active 4,329,772,968–4,329,789,352 bytes; host swap rise 0 in these three
calls, thermal nominal. These are bounded observations, not sustained evidence.
Retained-output audit: pass; candidate: reject; three attempted, one skipped.

The response is no longer constant no-change, but wording and control drawings
both differ from the prior candidate, so no causal role-label claim is made.
Fixed foreground pixels do not alone prove an unambiguous semantic nuisance
oracle. Preserve this failure and do not redraw/tune against its outputs.

Next bounded Grok review under the clarified Stage A intent uses original prompt,
binder, exact scene output, construction and relevant choice traces to distinguish
oracle ambiguity from decoding/model limits. One text-only request, same existing
subscription route, no tools or retry. No full controls or original packets run.

Host recorded for this run: Apple M4, 17,179,869,184-byte unified memory,
arm64, macOS 27.2.1 build 26B131. Six synthetic 960x540 RGB PNG rows per call;
no video sample rate or FFmpeg invocation, image processor as frozen runtime.
Required per-call receipts retain thermal, host swap baseline/peak, sampled
RSS and MLX active/cache/peak values. No sustained-throughput claim.
An in-memory substitution of transition_before with transition_after in the
actual scene token receipt is rejected; original artifacts unchanged.

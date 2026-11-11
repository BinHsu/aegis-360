# Current handoff

Updated: 2026-11-11T10:50:06+08:00
Repository: aegis-360
Branch: main
Baseline commit: 184d6df
Remote status: last recorded remote baseline BinHsu/aegis-360@9f93c4a had green validate CI; not refreshed this milestone; no push authorized.
Working tree at checkpoint: local visual-scene experiment scripts and records changed; verify Git status before continuing.

## Objective

Validate local Stage A visual evidence for the offline 360 auto-director.
Preserve chronology and most footage. Stage B remains gated.

## Last completed milestone

Code 486 authorized one text-only Claude Opus 5.5 judgment. It completed
with no tools or error and recommends distinct visual scenes within a common
story chapter. ADR 0010/0011 support separate evidence; no production chapter,
planner, camera or render behavior was changed. The prior owner-choice blocker
is superseded. See `docs/experiments/stage-a-visual-scene-v1-2026-11-11.md`.

The isolated visual-scene-v1 screen passed all 10 calls: four synthetic,
five exposed real cases and one repeat of exterior/interior. All four natural
negatives stayed same; exterior/interior became changed twice, identical bytes.
This is development evidence only. Original holdout labels/results remain
unchanged (relation 4/5 cases, artifact 5/5 negatives, each repeated).

## Repository state

Local changes are scoped to experimental prompts, wrappers, audit and records.
Source footage/pixels/runtime/model remain on T7. No remote publication.
The new reviewer batch is prepared locally, not submitted.

## Verified

- Visual-scene audit: 10 expected observations, zero unexecuted, strict schema,
  image/request/output/prompt binding and repeat equality.
- Original two-source audit remains 18/20 matched invocations; old gate failed.
- Existing auto-directed slice tests: two passed, zero skipped.
- Eight central replication images inspected personally; local labels frozen.
- Four new pairs use familiar sources; they are not an unseen-source holdout.

## Rejected

The earlier SmolVLM2 candidate remains rejected. RS-25 same-site relocation
remains semantically ambiguous, not a scored Qwen hit/miss. Original
NBL/Anitkabir labels are not retrospectively changed to rescue its failed gate.
Claude's untested hysteresis/yaw/weight suggestions are not adopted.

## Pending

Authorize the exact four-request Grok batch in
`.task-ledger/visual-scene-replication-review-v1/batch.json`, SHA-256
`d8e26813eecf1c5388fa32bfd851931967194b0414077bac6cc18c3bfdca0c85`.
Its authorization state is prepared-not-authorized; code 486 is consumed.
After valid new approval, rehash all payloads and verify Cursor destination,
then run each manifest once. Resolve reviewer disagreements before local Qwen
replication. Do not tune the prompt on the new pairs.

Static/palette synthetic runs observed about 2.30/0.29 GB system swap rise;
other eight calls observed zero. The counter is host-wide, not attributable.
Quiet-host attribution and sustained resource acceptance remain unverified.
Fresh artifact positives and broader unseen-source evidence are still missing.

## Next commands

Read-only checks from repository root (do not rerun consumed inference):

```sh
python3 scripts/audit_stage_a_visual_scene.py
python3 scripts/audit_stage_a_two_source_qwen.py
python3 -m unittest tests.test_auto_directed_slice -q
python3 scripts/check_handoff.py
git diff --check
git status --short
```

After the new exact batch is authorized, use the existing one-shot
`scripts/run_cursor_acp_direct_images.py` with each of manifest-1.json through
manifest-4.json in the local batch directory. Rehash before launch and inspect
existing results first; no automatic retries.

## External artifacts

Relative to AEGIS_DATA_DIR: `build/stage-a-product-granularity-approved-v1/`
contains Claude receipt; `build/stage-a-qwen-visual-scene-prompt-v1/` is frozen.
`build/stage-a-qwen-visual-scene-synthetic-v1/` and
`build/stage-a-qwen-visual-scene-real-v1/` contain completed local observations.
`build/stage-a-visual-scene-replication-v1/` contains 24 PNGs, key and hashes.
Original evidence remains under `build/stage-a-two-source-nov09/`.

## Active agents

None. All Claude and Qwen invocations completed. The four-request Grok batch
has not started. Main session owns integration and the local SQLite ledger.

## Safety and claims

Scene evidence does not authorize chapter boundaries, cuts or camera commands.
No full-video expert viewing, general accuracy, memory readiness, or Stage A
acceptance is claimed. Independent labels and new-pair Qwen results remain
unexecuted. The new batch is a genuine outbound-payload authorization boundary.

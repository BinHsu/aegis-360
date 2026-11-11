# Visual scene evidence v1 — 2026-11-11

## Decision and scope

The owner authorized code 486 for one text-only Claude judgment. The exact
manifest hash is 8b69003513d5a9241f9703d5e7da68c6dc6b754da785d0b9c98fb5eec56dbd76.
Claude Opus 5.5 completed with tools empty and no error. It recommends a new
visual scene within the same chapter for the exterior-to-interior example,
and says no owner-only choice is needed. Main-agent review agrees that the
separation fits ADR 0010 and ADR 0011: scene evidence has no chapter-map,
cut, reorder or renderer authority. Previous scored results stay unchanged.

Do not adopt the reviewer's unsupported claims that chapter changes only
when activity changes, or that this primitive can measure camera translation.
Do not adopt its suggested hysteresis seconds, faster yaw, or planner weight
changes without separate evidence. Current work changes only an isolated
experimental prompt, not production planning or rendering.

## Frozen local screen

Freeze visual-scene-v1 as a separate prompt asset tree using the existing
schema and native runtime. Run static, palette-only, cyclic tile rotation,
and drawn scene-change controls once in that order. Require same, same,
same, changed respectively; stop on first failure. If these pass, run all
five already exposed NBL/Anitkabir cases once and repeat case 03 once. Expect
same for cases 01/02/04/05 and changed for case 03. This is development only:
no new acceptance claim is allowed from these exposed cases. An independent
fresh scene-positive/negative set is required after a successful screen.

## Must still work after this change

- Static, palette and cyclic rotation invariance: measured by the four-arm
  native screen, including the existing positive scene control.
- Natural same-setting behavior: measured on four exposed negative pairs.
- Native input order, strict JSON, prompt/model hashes, offline network denial,
  write confinement and resource limits: use unchanged verified runners.
- Original prompt and results: new paths; original tree/hash audit remains valid.
- Chronology, footage retention, chapter mapping and motion constraints: no
  production callers are modified; existing planner tests check shared code.
- Other machines: unverified, outside the reference-machine POC requirement.

## Unverified scope

Natural occlusion abstention, different activity in the same setting,
room-to-room transfer, sustained runtime and blind viewer preference are not
established by this development screen. Neither scene thresholds nor chapter
boundaries are implemented by this experiment.

## Result

All 10 invocations completed with strict expected JSON and no skipped calls:
four synthetic controls passed; four natural negatives returned same; the
exposed exterior/interior case returned changed twice with identical bytes.
The old prompt returned same twice on that exact image packet. This demonstrates
the changed behavior on a development case, not generalization or a repaired
score for the old frozen holdout. Input/request/output/prompt hashes and retained
metrics/trace JSON pass `scripts/audit_stage_a_visual_scene.py`.
The original holdout audit still passes with its original 18/20 label matches.
Two existing auto-directed slice tests pass; no production code was changed.

Resource caveat: the static synthetic invocation observed 2,297,304,187 bytes
of system swap rise, followed by 290,182,922 bytes for palette_step. The other
eight calls observed zero rise. Inspection of `swap_bytes` confirms this is
host-wide `vm.swapusage`, not attributable process memory. The inherited
5 GiB emergency threshold did not fire; this does not satisfy a no-swap
performance claim. No controlled quiet-host attribution or sustained run was
performed. Resource acceptance remains open. Do not change the threshold or
claim memory readiness from these semantic results.

Next: freeze four new pairs from the existing two sources, obtain independent
labels before Qwen, and report them as within-source replication. A separate
new-source holdout and fresh artifact positive remain necessary. No production
scene/chapter boundary or planner weight change follows from this screen.

# Qwen six-row bounded-cache controls — 2026-11-17

## Frozen treatment

The first six-row candidate stopped on host swap before semantic output.
Keep that result rejected as an executable control attempt; do not rerun it.
This separate runtime sets only the process-local MLX free-cache limit to
256 MiB and samples active/cache/peak memory once per second. The same six
960x540 inputs, image processor, prompt, schema, binder and generation settings
are retained. No system memory setting, precision, source dependency, network
permission or emergency threshold changes.

The pinned MLX Memory.swift documents that cacheLimit normally follows the
memory limit and recommends smaller caches for constrained applications. The
existing Qwen implementation already uses per-image vision attention and
512-token prefill. Excess free-cache retention is a hypothesis; host-wide swap
alone does not establish causality. The added memory-progress JSONL is bounded
by the unchanged 120-second runtime limit and contains no pixels or identities.

Freeze: `stage-a-qwen-six-row-cache-freeze-v1.json`. Runtime binary SHA-256:
`43849da42223aaa1af9e6991fd6e197a4c8b090be324dd2abcdbc6751bcdad3d`.
Offline build completed in 106.09 seconds using existing pinned dependencies;
all build/cache products are on T7. No new acquisition occurred.

Fresh drawings use an indoor static setting and a changed fixed palette;
the scene-positive direction is now interior to exterior. The previous
candidate emitted no semantic prediction; these are not label-driven repairs.
The main agent inspected both scene states before inference. Controls retain
the predeclared order and classes: static/no-change, tile permutation/no-change,
scene/story-change, missing stripe/artifact, grayscale/abstain. Each runs twice,
serially in fresh processes. The same near-identical tile/permutation and
synthetic-only limits apply as in the prior protocol.

Five bounded no-model probes must pass for this exact binary before static
inference. Any invalid receipt, wrong class, nonidentical repeat, resource stop
or isolation failure rejects this candidate, skips remaining controls, and
leaves original Stage A packets gated. Do not edit prompts on these controls.

## Must still work after this change

- Original prompt/schema/binder and all six-row image/grid/token accounting
  remain byte-identical or unchanged in behavior and are independently hashed.
- Existing model, old pair/six-row runtimes and failed results remain preserved.
- Original native read/write/network confinement, cleanup and postchecks apply.
- Keep 120 s wall, 8 GiB sampled RSS, 5 GiB host swap rise and thermal stops.
- Fifteen existing focused checks passed for the shared receipt/semantics/planner
  code; the new timer/cache behavior requires actual native runtime observation.
- No planner/render integration, original-case passage, sustained performance,
  natural-image accuracy, other-machine or causal swap claim follows.

## Result: scene-positive semantic rejection

All five no-model probes passed on the exact binary. Five of ten predeclared
model calls completed operationally; the remaining five were skipped after
the first scene-positive miss. No original Stage A packet ran.

| Case/run | Bound class | Expected | Controller seconds | Host swap rise bytes |
| --- | --- | --- | ---: | ---: |
| static/first | no_semantic_change | no_semantic_change | 55.683 | 0 |
| static/repeat | no_semantic_change | no_semantic_change | 55.368 | 0 |
| rotation/first | no_semantic_change | no_semantic_change | 67.168 | 3,555,071,099 |
| rotation/repeat | no_semantic_change | no_semantic_change | 55.873 | 58,521,026 |
| scene/first | no_semantic_change | story_change | 55.718 | 0 |

All five stdout payloads are byte-identical, SHA-256
`8a543b23eebb83fb23cd77139b9c38518028d831dfef3eccf985467e13375e1a`.
Static and rotation repeats pass. The positive misses and rejects the candidate;
a negative-only pass cannot establish change detection. Scene repeat, artifact
first/repeat and palette first/repeat remain unexecuted. Stop conditions held;
no prompt/schema/binder edit or automatic rerun followed the miss.

Every receipt has six matching ordered image hashes, six [1,34,60] grids,
510 visual tokens per image, 3,060 visual tokens total and 3,461 input tokens.
Static has one image hash repeated six times. Scene has three indoor hashes
followed by three distinct outdoor hashes. Group cleanup and native postchecks
passed. Required final MLX metrics and in-flight traces exist for all five.
MLX peak active memory was 4,303,639,304–4,305,687,300 bytes. The first static
sampled RSS peak was 1,389,232,128 bytes; do not interpret RSS as all unified
memory. Thermal stayed nominal in these runs. Controller time includes hash
and proof overhead, so the table is not model-only throughput. The first static
trace spans 44.8 seconds from before load to after generation.

The memory recovery is bounded evidence, not causal attribution: the cache
setting is a reclamation target, not a strict instantaneous cap, and sampled
cache values can temporarily exceed 256 MiB. Host swap still increased during
the rotation pair. This does not establish no-swap or sustained readiness.

## Diagnostic localization

The scene-positive output marks activity and setting same, both states observed,
transition support insufficient, participant configuration same, and all four
nuisances absent. This is valid closed output that the original binder correctly
maps to no_semantic_change. The semantic observation is wrong for the authored
scene change; the binder is not repaired by relabeling it.

At the scene setting_relation value, same has raw/masked score 34.75 and changed
has raw/masked score 30, with bias_zone none. At the static setting choice,
same scores 39.25; changed is outside the retained top five. Thus the raw scores
respond to different inputs but the categorical output collapses. This rules
out identical supplied pictures and active decoder bias at that selected choice;
it does not prove complete visual-path correctness or causal model incapacity.

The adapter supplies all six images but only the generic user text 'Inspect the
six ordered rows.' It does not explicitly transmit the already-public temporal
row roles. Explicit role association is a next-treatment hypothesis; video input
is an alternative with temporal-patching/resize risks. Neither has been tested.
Do not retune on this failed control set or touch original Stage A cases yet.

## Audit and continuation

`python3 scripts/audit_stage_a_qwen_six_row_cache_controls.py` verifies frozen
source/manifest hashes, five native probes, per-run output/request hashes,
six-image receipts, strict observations, final metrics, telemetry setting and
actual repeat bytes. It returns audit pass, candidate reject, five completed and
five uncompleted. A controlled in-memory stdout corruption is rejected at the
stdout hash check; original files remain unchanged.

The controller's identical_repeat=true on first runs means not applicable;
the audit emits null there and independently compares only completed repeats.
Raw results remain on T7 under
`build/stage-a-qwen-six-row-cache-controls-v1/runs/`.

Code-369 Grok diagnostic reviews both completed, in 128.0 and 131.1 seconds,
with the specified High Fast model, ask mode, end_turn and no tool use.
Request hashes and configuration receipts match the exact approved batch.
Review 1 favors explicit public temporal roles; review 2 rejects transition
role wording as answer leakage and favors reversal/shuffle diagnostics.
See `stage-a-row-role-adjudication-2026-11-19.md` for evidence and the unresolved
contract disagreement. No successor inference or original packet ran.

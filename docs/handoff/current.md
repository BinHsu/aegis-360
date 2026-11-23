# Current handoff

Updated: 2026-11-24T05:09:07+08:00
Repository: aegis-360
Branch: main
Baseline commit: f77b0ca
Remote status: not refreshed; no push authorized.
Working tree at checkpoint: checkpoint covers scoped occlusion, 8B, grammar and vision-alignment evidence. Preserve preexisting untracked scripts/run_cursor_acp_text_review.py.

## Objective

Continue until original Stage A passes all six fixed labels in two identical
runs, with smoke, lineage, isolation and performance evidence. Preserve original
observer prompt/schema/binder and failed trials. Grok 4.7 High for normal reviews;
Claude only sufficiently reasoned adjudication of substantive disagreement.
Owner clarified369 binds this Stage A intent; retain route/data/cost guardrails,
isolated hashed snapshots and per-run receipts. No remote publication authority.

## Last completed milestone

Closed model-free schema compiler fixes ignored if/then by an equivalent union.
Original schema/prompt/binder unchanged.134 native slow replays and280 fast-forward
replays including exact retained 4B outputs pass.118,098 finite enum objects match
validator,59,050 legal. Altered schema rejected. Grok 223-second review found an audit gap;
fixed and demonstrated with a deliberate old-grammar structural false positive.
See docs/experiments/stage-a-grammar-conditional-repair-2026-11-22.md.
No neural inference, model/KV-cache integration or semantic pass follows.

## Repository state

Local commits 596d85a and f77b0ca retain earlier diagnostics/checkpoint fixes.
Current files add occlusion rejection, pinned 8B acquisition/load/static failure,
and model-free grammar repair. No push. Earlier automatic-approval usage failure
was recovered; it is not a current blocker. No unrelated files modified.

## Verified

- Occlusion 4B: five probes pass, static pass, scene false nuisancefields;2/4 calls,
  repeats skipped, retained audit pass/candidate reject.
- Pinned 8B:17 files, 5,776,640,252 bytes independently verified;1,258 tensor spans.
  Stale 750-key index retained; existing loader explicitly falls back to 2 shards.
  Separate 16-file read-only runtime verified; Git metadata preserved outside it.
- 8B load: five probes and bounded materialization pass;43.357s overall,
  MLX peak 5.761 GB, swap rise 3.874 GB, nominal thermal.
- 8B static: native checks/input roles pass;83.648s overall,MLX peak 6.970 GB,
  swap rise 0.586 GB. Noncanonical abstention invalid;scene skipped.
- Grammar134slow/280 fast-forwardreplays plus118098parsedobjects pass.
  First harness Fork and second post-EOS mask API failures retained; neither passed.
- 32focused receipt/binder/acquisition/prerequisite tests plus5 grammar oracle
  tests pass,zero skips. Handoff and diff checks pass at latest check.

## Rejected

Original Smol 3/6 and all 4B/8B candidate failures remain rejected. No relabeling,
third redraw, forced observed, decoder logit bias, or new model sweep. No Stage A pass.
Grok accepted correction that unchanged argmax cannot prove no visual conditioning;
withdrew ablation. No unresolved disagreement or Claude call in this milestone.

## Pending

Vision header/source alignment passed its bounded checks. Claude rejected
Grok's GELU change based on the official architecture; no implementation change.
Next bounded item: weight-free pixel-value parity against existing Pillow. Receipt
shape alone does not prove vision features influenced model inference. Do not
infer semantic capacity or integration correctness from keys alone.
Grammar compiler is proven in isolation; production generation integration and
all original acceptance calls still remain. Original gate not eligible.

## Next commands

```sh
python3 scripts/audit_stage_a_qwen8b_controls.py
python3 scripts/audit_stage_a_grammar_replay.py
python3 scripts/audit_stage_a_grammar_fastforward.py v2
python3 scripts/check_handoff.py
git diff --check
```

Next implementation work is read-only pinnedvision alignment audit. Do not rerun
completed model calls, acquisition, or replay directories. New experiments use
separate frozen evidence, preserve original requirements and resource stops.

## External artifacts

Relative to approved AEGIS_DATA_DIR:

- build/stage-a-qwen-occlusion-controls-v1/: blindcertificate and failed4B pair.
- models/qwen3-vl-8b-instruct-mlx-4bit/: pinnedsource and acquisitionstatus.
- build/stage-a-qwen8b-model-runtime-v1/: separate readonlyruntime.
- build/stage-a-qwen8b-load-v1/ and stage-a-qwen8b-controls-v1/:8B receipts.
- build/stage-a-grammar-replay-v1/,v2/,v3/:failed harnesses and successful replay.
- build/stage-a-grammar-fastforward-v1/evidence-v2/:280checks/retained 4Blineage.

## Active agents

None. Grok vision review and Claude GELU conflict adjudication completed.
Preparing the next bounded weight-free pixel parity check; no model inference.

## Safety and claims

Original semantic/resource limits unchanged. No production planner/render
integration, remote publication or new third-partycode/packages. Synthetic
success and grammarvalidity are not natural accuracy, story authority or StageA.
No closed-lid/session-survival claim. RSS is not unified memory; swap observed.

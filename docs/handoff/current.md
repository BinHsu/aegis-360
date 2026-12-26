# Current handoff

Updated: 2026-12-26T13:27:56+08:00
Repository: aegis-360
Branch: agent/issue-1
Baseline commit: facba7f
Remote status: Draft PR #3 for #1 incorporates origin/main at 7a2ef95. Check CI on the latest head before merge.
Working tree at checkpoint: Launcher timeout fix, tests and evidence. Preserve untracked scripts/run_cursor_acp_text_review.py and the separate uncommitted AGENTS.md reload rule.

## Objective

Continue until original Stage A passes all six fixed labels in two identical
runs, with smoke, lineage, isolation and performance evidence. Preserve original
schema/binder and failed trials. Owner now permits observer prompt/adapter redesign. Grok 4.7 High for normal reviews;
Claude only sufficiently reasoned adjudication of substantive disagreement.
Owner clarified369 binds this Stage A intent; retain route/data/cost guardrails,
isolated hashed snapshots and per-run receipts. No remote publication authority.

For #1, cancel policy delivery permanently on timeout and refuse publication.

## Last completed milestone

The coordinator requires both PGID and SID ownership. Late ownership after
timeout enables group cleanup without registering the closed writer again.

Handoff validator on pull requests (2026-12-26): CI checks out a detached merge
commit, so the Branch check could never pass there. It now reads GITHUB_HEAD_REF,
accepts an inherited checkpoint on main after a merge, and requires a pull
request's baseline to be on its base branch. See docs/handoff/README.md.

Task 1103 Option C, zero model inference (2026-12-25):

1. Local checkpoint cb82fe4 (114 files) preserves all earlier Stage A evidence.
   The full record of intents 986 through 847 is in this file at that commit.
2. v2 observation contract. The model emits ten fields; status is derived
   (abstain only when all ten are weak) and the original validator and binder
   run unchanged on the materialized document. Contract:
   src/aegis360/stage_a_observation_v2.py, prompts/stage-a-visible-state-v2/,
   tools/stage_a_vlm/StageAObservationGrammarV2.swift.
3. Draft v2 held-out generator with cross-case PNG dedupe and true checker
   offsets: scripts/prepare_stage_a_factorial_heldout_v2.py. Design and open
   problems: docs/design/stage-a-factorial-heldout-v2.md. Unfrozen and unrun.

Not a Stage A pass. No evidence yet that v2 improves accuracy.

## Repository state

Stage A work through facba7f is on origin/main. v1 grammar, schema, binder, generator,
mapping, checker and freezes are hash-pinned and unchanged; v2 is new files.

## Verified

All eight portable transport event tests passed. Substitute children caught
both a bypassed SID check and removal of main-loop KILL in mutation tests.
The delayed-session regression fails on facba7f with EBADF and passes
with the writer fix. Both descriptor controls fail on the original implementation. Removing
the SID check in a disposable export failed at the first policy write.
Portable discovery on macOS 27.2.1 arm64, Python 3.14.11: 1,146 tests,
90 skipped, no failures. The two host-enabled runs passed 129 and 22
tests, including the 37-case rebuild. Use a process-local open-file limit
of 8192. See docs/experiments/sparse-story-launcher-timeout.md for the
launcher and substitute descendant boundaries. Handoff and diff checks pass.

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
- Retained v1 pixel processor only:2.88s,173,948,928-byte sampledRSS,no swap rise,nominal
  thermal. Safetensors-denial and harmless-read canaries both pass.
- 32focused receipt/binder/acquisition/prerequisite tests plus5 grammar oracle
  tests pass,zero skips. Handoff and diff checks pass at latest check.
- v1 held-out run root causes, recomputed from retained receipts: status abstain
  forced all ten fields in 19/40 calls (15 of 20 B0, 4 of 20 B1). Status margins
  for those 19: median 1.75, 5 at or below 1.0, max 5.75; most were not near ties.
- v1 checker phase gives 2 patterns over 17 phases (pair collision 0.7924).
  c17/c29 are the only duplicate pair; early PNGs are also shared by
  c01/c02/c06/c22, c14/c20 and c18/c40. 64 distinct PNGs, 39 distinct pairs.
- v2 contract: all 59049 ten-field documents valid, exactly one derives abstain;
  each of 30 field values leaves 19683 completions. Mutations are caught.
- v2 native token replay, tokenizer only: 75 cases match intent; all ten fields
  stay open after weak values, v1 after status abstain leaves 0 of 10 open.
  Evidence: docs/experiments/stage-a-grammar-contract-v2-replay-evidence.json.
  The 4B and 8B tokenizer files are byte-identical.
- v2 draft set re-hashed from disk: 40 cases, 70 distinct PNGs, none shared
  across cases, none from v1; pixel verifier passes 40/40; one re-seed used.
- 208 Stage A tests pass, zero skips (Swift emit test runs on macOS only, not CI).
- CI portability, confirmed by the facba7f CI run: CI installs Pillow 12.2.0; three tests skip
  without the external disk; one frozen-PNG-hash test skips on zlib-ng Pillow wheels.

## Rejected

Original Smol 3/6 and all 4B/8B candidate failures remain rejected. No relabeling,
third redraw, forced observed, decoder logit bias, or new model sweep. No Stage A pass.
Grok accepted correction that unchanged argmax cannot prove no visual conditioning;
withdrew ablation. Vision GELU disagreement was adjudicated by Claude; proposed change rejected.

## Pending

Bin to decide whether substitute descendant coverage suffices for #1.

Original Stage A remains unpassed; six labels, schema, binder, thresholds and old
failures stay unchanged. Semantic authority: ADR0012.

Prior diagnostics, all consumed and never to be rerun:
- 4B B,C,D,A once: B,C match; D and A miss. Two blind observers (Claude, Grok)
  support the frozen expectations; the binder is faithful.
- 8B v1/v2 stopped on swap; v3 ran B,C,D,A once: 1/4 class matches.
- The 48 px shift survives the image processor (776/2040 patches differ), and D/A
  field values were free choices with small margins, so the models respond weakly.
- v1 held-out 2x2, 40 calls once: pre-registered verdict H2, not a pass.

Every report must still assess decision-as-root-cause, independent evidence,
counterfactuals, missing coverage and reopening recommendation. Camera-mounted
anchors, tracked subjects during viewpoint change and translation carrying event
meaning remain unresolved policy counterexamples.

Open ADR0012 challenge: all 16 non-abstained v1 B1 cases answered foreground
absent, so F0B1 6/8 correct is not evidence of perception.

Owner decisions needed before any v2 freeze or run:
1. F1B1 ghost. The repaint leaves a sprite-shaped patch of old background where
   the sprite was, only in F1B1. v1 has it too, so it is a possible confound in
   the v1 F1B1 0/8 (untested). Fixing it changes the repaint and the
   replaced_fraction definition. Recommendation: fix before freezing.
2. Near-duplicates. Closest early images differ in 1.78% of pixels (m20/m24);
   m03/m07 differ by a 1 px offset. Recommendation: set a minimum difference.
3. Run design. v2 changes grammar, prompt and images together. Recommendation:
   run v1 and v2 contracts on the same new set so an effect can be attributed.

Still to build before a run: v2 adapter/runner and a v2 operational-failure
binder (the v1 failure functions would reject valid v2 output). Then fresh blind
labels, a freeze and a new owner run intent. Do not compare v1 and v2 abstention
rates: one non-weak field makes a v2 document observed.

## Next commands

```sh
python3 -m unittest tests.test_sparse_story_transport_event -v
```

```sh
python3 scripts/check_handoff.py
git diff --check
python3 -m unittest discover -s tests -p 'test_stage_a_*.py'
```

## External artifacts

Relative to approved AEGIS_DATA_DIR:

- build/stage-a-factorial-adjudication-input-v1/: four exact image-only copies.
- build/stage-a-foreground-factorial-v1/: original and translated diagnostic pairs.
- build/stage-a-factorial-blind-input-v1/: eight exact image-only review copies.
- build/stage-a-qwen4b-repaired-controls-v1/: five probes pass;static pass,scene reject.
- build/stage-a-qwen-repaired-controls-v2/: five probes pass; static semantic reject.
- build/stage-a-qwen-repaired-adapter-v1/: grammar/processor integrated runtime.
- build/stage-a-qwen-repaired-controls-v1/: five probes pass; static swap stop.
- build/stage-a-bicubic-probe-v1/: coefficient isolation, default exact control.
- build/stage-a-qwen-pillow-packages-v1/: isolated Qwen-only coefficient patch.
- build/stage-a-pixel-parity-adapter-v2/: corrected processor runtime.
- build/stage-a-pixel-parity-v2/: seven-row numeric pass; RSS unmeasured.
- build/stage-a-pixel-parity-v1/: frozen references,native tensors,rejected audit.
- build/stage-a-qwen-occlusion-controls-v1/: blindcertificate and failed4B pair.
- models/qwen3-vl-8b-instruct-mlx-4bit/: pinnedsource and acquisitionstatus.
- build/stage-a-qwen8b-model-runtime-v1/: separate readonlyruntime.
- build/stage-a-qwen8b-load-v1/ and stage-a-qwen8b-controls-v1/:8B receipts.
- build/stage-a-grammar-replay-v1/,v2/,v3/:failed harnesses and successful replay.
- build/stage-a-grammar-fastforward-v1/evidence-v2/:280checks/retained 4Blineage.
- build/stage-a-factorial-heldout-v1/ and -run-v1/: frozen v1 set and its one run.
- build/stage-a-factorial-heldout-v2-draft/: unfrozen draft; regenerate elsewhere.
- build/stage-a-grammar-contract-v2-replay-v1/: tokenizer-only native replay build.

## Active agents

No agent is active. No model inference or external review is running.

## Safety and claims

Original semantic/resource limits unchanged. No production planner/render
integration, remote publication or new third-partycode/packages. Synthetic
success and grammarvalidity are not natural accuracy, story authority or StageA.
No closed-lid/session-survival claim. RSS is not unified memory; swap observed.

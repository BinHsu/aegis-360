# Current handoff

Updated: 2026-12-26T14:55:00+08:00
Repository: aegis-360
Branch: agent/issue-2
Baseline commit: 691caf3
Remote status: PR #3 merged at 691caf3. Draft PR #4 incorporates 691caf3. Verify CI on its latest head.
Working tree at checkpoint: paired v2 controls, tests and draft reports ready for review.

## Objective

Continue until original Stage A passes all six fixed labels in two identical
runs, with smoke, lineage, isolation and performance evidence. Preserve original
schema/binder and failed trials. Owner now permits observer prompt/adapter redesign. Grok 4.7 High for normal reviews;
Claude only sufficiently reasoned adjudication of substantive disagreement.
Owner clarified369 binds this Stage A intent; retain route/data/cost guardrails,
isolated hashed snapshots and per-run receipts. No remote publication authority.

For #1, cancel policy delivery permanently on timeout and refuse publication.

## Last completed milestone

Issue #2 adds synthetic QA, an offline callback/replay runner and a v2
failure binder. Replay retains earlier observations on a bad capture and
reports the affected packet separately from model failures. See
docs/experiments/stage-a-factorial-heldout-v2/ for draft evidence.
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
mapping, checker and freezes are hash-pinned and unchanged; only v2 changes here.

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
- Python 3.14.11, Pillow 12.2.0. Portable discovery ran 1,171 tests with
  90 skips and no failures. Stage A skips include three external-data tests
  and a classic-zlib PNG reference. All 160 draft file and RGB hashes matched.
- Draft generation verified 40/40, 70 distinct rasters and no v1 RGB overlap.
  All four arms share late positions. Both movement arms average 41.6 px
  overall and 44 px in main. The regression failed all ten indices before
  pairing B0. Shuffled reads scored 38/40 and 40/40. Native inspection
  confirmed c35 moves and c14 stays fixed. No visible ghost.
- Replay tests pass for missing, changed, oversized and malformed captures.

## Rejected

Original Smol 3/6 and all 4B/8B candidate failures remain rejected. No relabeling,
third redraw, forced observed, decoder logit bias, or new model sweep. No Stage A pass.
Grok accepted correction that unchanged argmax cannot prove no visual conditioning;
withdrew ablation. Vision GELU disagreement was adjudicated by Claude; proposed change rejected.

## Pending

Review c35 and c14 and the checker edges in c29 and c15 before freezing.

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

Before freezing, review the replacement geometry and independent labels.
Choose a fresh private permutation seed because the draft assignment is public.
The v1 ghost may have affected F1B1 (0/8). This remains untested. Compare
both contracts on the same new images to separate input and contract effects.
Do not compare abstention rates directly. One non-weak v2 field suffices
for observed status. Native integration, runtime sealing, a freeze and a new
owner run intent remain outstanding.

## Next commands

```sh
python3.14 -m unittest tests.test_stage_a_factorial_heldout_v2 -v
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

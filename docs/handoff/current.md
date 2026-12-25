# Current handoff

Updated: 2026-12-15T05:55:00+08:00
Repository: aegis-360
Branch: main
Baseline commit: b9431aa
Remote status: not refreshed; no push authorized.
Working tree at checkpoint: checkpoint covers scoped occlusion, 8B, grammar and vision-alignment evidence. Preserve preexisting untracked scripts/run_cursor_acp_text_review.py.

## Objective

Continue until original Stage A passes all six fixed labels in two identical
runs, with smoke, lineage, isolation and performance evidence. Preserve original
schema/binder and failed trials. Owner now permits observer prompt/adapter redesign. Grok 4.7 High for normal reviews;
Claude only sufficiently reasoned adjudication of substantive disagreement.
Owner clarified369 binds this Stage A intent; retain route/data/cost guardrails,
isolated hashed snapshots and per-run receipts. No remote publication authority.

## Last completed milestone

Intent583/814 held-out 2x2 run (corrected 4B, 40 calls once each, 2026-12-18
11:41-12:25): runner exit 0, 40/40 observation_complete, no fence stop. Per call
58-92s (median 63s), RSS max 1.09GB, swap rise max 3.59GB (median 0.06GB), root
free >=15GB. Auditor (fail-closed, hardened) verdict H2, acceptance_authority=false:
foreground correct F0B0 1/8, F0B1 6/8, F1B0 2/8, F1B1 0/8; p_same 3/16,
p_repl 6/16, Fisher p .943. Not a Stage A pass; ADR0012 retained. First launchd
attempt hung at Python startup (no model call; ~/Documents access), so the run used
a user zellij pane; stale c32/once (0 invocations) is preserved under T7
stage-a-factorial-heldout-run-v1/quarantine-aborted-prelaunch-c32-once-0invocations-20261218.
Audit json: scratchpad 1103-audit-814.json. Never rerun the 40 cases.

Item15 local corrected-4B diagnostic ran B,C,D,A once each, in order, with no
transport,isolation,receipt or resource failure. Per call: B 69.0s,0.65GB RSS,3.82GB
swap rise; C 57.6s,1.16GB,0.40GB; D 58.0s,0.91GB,0.49GB; A 58.0s,1.16GB,0.17GB;
thermal nominal; limits 120s,8GiB RSS,5GiB swap rise. B and C match the frozen
contract. D observed foreground_rearrangement present (expected absent), class
abstain not story_change. A observed it absent (expected present) and
viewpoint_change absent (expected unclear), class story_change not abstain.
Audit pass, acceptance_authority=false. Results under
T7 build/stage-a-visible-state-local-diagnostic-v1/runs/{B,C,D,A}/once/. Freeze
seal c07f4c9ad02d78bb0f572dc79d80f98045c07bd2ea2a6515e2859b79b16e7ef4. Not a Stage A
pass. Never rerun B,C,D,A, the probes or code355.

## Repository state

Local commits 596d85a and f77b0ca retain earlier diagnostics/checkpoint fixes.
Local b9431aa records occlusion,8B,grammar and vision-alignment evidence.
Current scoped files preserve failed v1 parity and add isolated coefficient diagnosis
and seven-row v2 numerical pass. No push. Earlier automatic-approval usage failure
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
- Retained v1 pixel processor only:2.88s,173,948,928-byte sampledRSS,no swap rise,nominal
  thermal. Safetensors-denial and harmless-read canaries both pass.
- 32focused receipt/binder/acquisition/prerequisite tests plus5 grammar oracle
  tests pass,zero skips. Handoff and diff checks pass at latest check.

## Rejected

Original Smol 3/6 and all 4B/8B candidate failures remain rejected. No relabeling,
third redraw, forced observed, decoder logit bias, or new model sweep. No Stage A pass.
Grok accepted correction that unchanged argmax cannot prove no visual conditioning;
withdrew ablation. Vision GELU disagreement was adjudicated by Claude; proposed change rejected.

## Pending

Original Stage A remains unpassed. Corrected4B preserves static success but
still marks scene viewpoint_change and foreground_rearrangement present;
original binder derives abstain instead of story_change. Static and scene
stdout are each byte-identical to their uncorrected4B counterparts.
This is semantic rejection, not runtime/resource failure. Retain8B rejections.

Current candidate: prompts/stage-a-visible-state-v1/. Authority: ADR0012.
Protocol: docs/experiments/stage-a-visible-state-v1-protocol.md.
Freeze: docs/experiments/stage-a-visible-state-freeze-v1.json.
Every subsequent report must assess decision-as-root-cause, independent evidence,
counterfactuals, missing coverage and reopening recommendation, even on success.
Camera-mounted anchors, tracked subjects during viewpoint changes and translation
carrying event meaning are explicit unresolved policy counterexamples.
Original six labels, schema,binder,thresholds and all old failures remain unchanged.

## Next commands

```sh
python3 scripts/check_handoff.py
git diff --check
```

Intent986 zero-inference A/D investigation converged (19:25). Codex adjudication
(read-only, 18:52) ranked: model-vs-label unresolved, ADR0012 second, binder last.
Evidence since: (1) offline binder counterfactual by the original derive_event_class
(0 model calls, 0 images opened): observed classes re-derive exactly; D flips to
story_change when foreground_rearrangement alone is set to expected; A needs BOTH
foreground_rearrangement and viewpoint_change at expected before class changes;
binder is deterministic and faithful, no fault found. (2) Blind visual record by a
fresh read-only Claude subagent that saw only images,prompt.txt and ADR0012: A
foreground present,viewpoint unclear; D foreground absent,viewpoint absent;
setting changed and transition supports in both. This matches the frozen
expectations on every disputed field; the 4B output is wrong on D foreground, A
foreground and A viewpoint. Recommendation: SUPPORTED EXPECTATION; the 4B model
misperceived. Caveats: one observer,same provider family,synthetic panels, early
image reused for rows 1-3; observer called A viewpoint arguable and D viewpoint
absent permissive ("may support absent"). A's class stays abstain under any A
viewpoint value because foreground present blocks story_change; D's story_change
depends on viewpoint absent. This is not independent label validation and not a
Stage A pass. Records:
scratchpad 1103-blind-visual-record-1903.md and 1103-binder-counterfactual-report.md.
Intent238 (20:00): an independent non-Claude blind observer (Grok4.7 High headless,
isolated snapshot of images,prompt,ADR only, no labels/4B outputs, no memory, plan
mode, no writes) read the images at pixel level and matched the frozen D/A
expectations on every disputed field and Claude's blind record. Two independent
blind observers now support the expectations; 4B is wrong on D foreground, A
foreground and A viewpoint. Still synthetic panels and the permissive D viewpoint
wording; not natural-footage evidence or Stage A passage.
Intent518 (8B diagnostic, 20:40): prep done with zero inference (new scripts
*qwen8b_visible_state_diagnostic, freeze docs/experiments/stage-a-qwen8b-visible-state-
diagnostic-freeze-v1.json seal 3b970800...ff84d, 17 tests pass 0 skips per Grok, 5/5
probes pass; probes do not load weights). B once then HARD-STOPPED: state=invalid,
monitor_stop_reason=swap_limit, swap rise 5,386,534,912 B vs stop 5,368,709,120
(over by 17,825,792 B, 0.3%), RSS 915,980,288 sampled (MLX peak ~6.25 GB), 58.8 s,
thermal nominal, empty stdout, returncode -15. Host swap baseline 10.82 GB, peak
16.2 GB; now swap used 13.8 of 15.4 GiB. C,D,A not launched; audit fail
(incomplete). No 8B semantic observation exists; this says nothing about 8B
accuracy. B once is consumed; no retry under this freeze. Receipts under T7
build/stage-a-qwen8b-visible-state-diagnostic-v1/runs/B/once/. Next needs owner
decision (see report): keep the stop and lower host memory pressure before a new
freeze/intent, or change the swap stop. Never rerun the 4B B,C,D,A, probes or code355.

Intent629 (8B freeze v2): B once stopped on swap_limit (rise 5.475 GB vs 5 GiB stop
at a 5.04 GB baseline, after v1 5.387 GB at 10.82 GB); no observation; receipts kept.
Intent914 (8B freeze v3, 21:20): swap-rise stop raised to 8 GiB by owner, root-free
>=10 GiB gate, seal 71224b9e...ba0295, 20 tests pass 0 skips per Grok (test shows
5.5e9 rise does not stop, 8.6e9 does), 5/5 probes pass. B,C,D,A each ran once, no
resource stop, audit pass/complete, acceptance_authority=false. Largest rise only
2.676 GB (B), so the 8 GiB raise was not what let the calls finish (the v1/v2 stops
were at higher-baseline-independent ~5.4 GB; rises vary between runs). Telemetry:
elapsed 101.2/79.2/81.1/81.0 s, MLX peak 6.995 GB, sampled RSS 0.73-1.42 GB, thermal
nominal. Semantics vs frozen expectations: B abstain (exp no_semantic_change), C
abstain (exp no_semantic_change), D story_change (matches), A story_change (exp
abstain; foreground and viewpoint absent instead of present/unclear, same two fields
as the 4B). B and C stdout are byte-identical (all-unclear abstain), D and A stdout
are byte-identical to each other AND to the 4B's A stdout (sha f6b44d0e...): the 8B
output did not differ between D and A images (a 48 px foreground shift) nor between B
and C, so D's match looks like the same answer as A's miss, not evidence of
perception. 8B class matches 1/4, worse than 4B 2/4 on these cases. Not a Stage A
pass; synthetic panels. Receipts T7 build/stage-a-qwen8b-visible-state-diagnostic-v3/.
Never retry these serials, rerun 4B B,C,D,A, probes or code355.
Intent274 (21:40) zero-inference image-path check (scripts/check_stage_a_image_path_tensors.py,
tests 5 pass 0 skips per Grok; no weights, no model call): the 48 px shift SURVIVES the
retained processor. Resize 960x540 -> 960x544 (width scale 1, so 48 px = 3.0 patch
columns), grid [1,34,60], 2040 patches/image. D vs A: 776/2040 patches changed (0.380),
processed max-abs 1.18, RMS 0.28; B vs C: 776/2040, max-abs 1.24; changes sit in the
figure/desk block in all four tiles, raw-changed patch recall 100%. I independently
confirmed D and A late images differ (PIL diff bbox 75,35-934,527). So the image path
is NOT why the 4B/8B answers coincide: the model-visible tensors differ, yet the
models' outputs do not (8B D=A byte-identical; B=C). Remaining causes (inferred, not
tested): model attention/insensitivity to small identical-layout foreground shifts,
the prompt, or decoding constraints. Not a Stage A pass. Next needs owner decision:
stop, or a new bounded design (for example a different prompt/packet under ADR0012 with
a held-out case set, or an observer with higher spatial acuity).

Intent416 (21:55) zero-inference decoder check (scripts/check_stage_a_decoder_forcing.py,
5 tests pass 0 skips per Grok; no weights): decoding is greedy argmax over the
grammar-masked logits, no temperature; retained choice-trace.json has per-step top-5
raw/masked logits for all 8 calls (not full-vocab, no fast-forward ids). The 8B D and
A foreground/viewpoint values were FREE enum choices, not forced: top-5 logits differ
between D and A but the argmax coincides (8B foreground D absent margin 0.25 over
present, A absent margin 0.75). 8B B and C: status freely chose abstain (margins 6.5,
1.5), then the abstain branch fast-forwards every other field, so identical strings
there are one shared decision. 4B A, 8B A and 8B D share stdout but their logits
differ (shared-token deltas 2.4-16.3). So "forced by the grammar" is refuted and
"model saw nothing" is not supported: the models respond to the input but weakly.
Measured foreground margins are directionally inverted in D/A (4B: D says present by
0.875, A says absent by 0.875; 8B: A more absent than D) while the 4B is correct
on B/C (B absent, C present), i.e. foreground judgement flips when the background is
also replaced (inferred, untested: entanglement of background change with foreground
rearrangement). Not a Stage A pass. Next needs owner decision: stop, or a new
ADR0012 design with held-out cases that vary foreground shift and background
replacement independently.

Intent735 (22:10): zero-inference design doc docs/design/stage-a-factorial-heldout-v1.md (unfrozen, unapproved, acceptance_authority false): held-out 2x2 (foreground shift x background replacement), N=8 per cell, new sprites/backgrounds/shifts, truth by construction plus pixel verification plus two blind observers, exclusion before inference, pre-registered H1 entanglement / H2 insensitivity / H3 compliant rule. Nothing generated or run. Next needs owner decision: approve case generation and freeze, revise the design, or stop.

Intent847 (2026-12-15 05:55): held-out 2x2 set generated, verified, blind-labeled and
FROZEN, unrun (docs/experiments/stage-a-factorial-heldout-freeze-v1.json, seal
979efe19...992e5d; verifier scripts/verify_stage_a_factorial_heldout_freeze.py, which I
re-ran: pass). 40 new synthetic cases (32 main + 8 stratum S, 8+2 per cell), 0 px
displacement error, mapping sha a57edb5a...6824. Blind labels from Claude subagents and
isolated headless Grok 4.7 (snapshots unchanged after runs; Grok also measured pixel
diffs) agree with construction truth on foreground and setting for 40/40, so 0
exclusions. Non-gating caveats: observers disagree on transition_support (8 partial-band
cases) and viewpoint (c05); both say transition_support=contradicts in all 20 B0 cases
where the mapping says insufficient; mapping unchanged. Run order seed 997064017,
fences strict (5 GiB swap-rise). 4 freeze tests pass 0 skips per Grok; 7 generator tests
per Grok (not re-run by me). No Qwen inference has run on this set; no run script or
packet builder exists. Next needs owner decision: approve a run intent (build six-image
packets and a 40-call 4B runner, about 40-50 min, five probes first), revise, or stop.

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

## Active agents

No agent is active. Item15 diagnostic is complete. No local model inference or
external review is running; nothing is committed or pushed.

## Safety and claims

Original semantic/resource limits unchanged. No production planner/render
integration, remote publication or new third-partycode/packages. Synthetic
success and grammarvalidity are not natural accuracy, story authority or StageA.
No closed-lid/session-survival claim. RSS is not unified memory; swap observed.

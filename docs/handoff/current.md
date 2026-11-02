# Current handoff

Updated: 2026-11-02T19:48:00+08:00
Repository: aegis-360
Branch: main
Baseline commit: 9f93c4a8c3371cdb9a79a58275a759e6f21b6b8c
Remote status: `main` push of baseline completed; exact-SHA GitHub `validate` CI passed (run 41245055592).
Working tree at checkpoint: separately frozen artifact-presence prompt and 11-arm diagnostic; verify status before further work.

## Objective

Build an offline 360-video auto-director. Current bounded work diagnoses why the
first guided SmolVLM2 Stage A semantic candidate failed 3/6 known labels, then
prepares an independent successor gate. Global planning owns view choice (ADR
0010). Stage B cannot consume the rejected Stage A classes.

## Last completed milestone

The last published milestone is the guided v3 diagnosis at `BinHsu/aegis-360@9f93c4a` with exact-SHA
green `validate` CI. A newer local milestone completed a bounded guided
field-choice trace on the frozen static and palette-step synthetic inputs.
Both diagnostic outputs matched the rejected v3 output byte for byte; at
the checked first value tokens, legal alternatives remained available and
the model's raw scores favored the emitted wrong values with no active bias.
See `docs/experiments/stage-a-guided-choice-trace-2026-11-01.md`.
The next local milestone prepared six anonymized center review cases, two per
Bellpuig, Old Ghost Road and Skiing, and froze a 38-file read-only reviewer
snapshot with attribution on T7. The owner-coded Grok request completed; all
six sampled center judgments agree with the local provisional review.
The frozen center-focused prompt v2 then ran on both original synthetic inputs.
Static no longer claimed an artifact, but palette-step produced identical JSON
and missed exposure change, so prompt v2 is rejected before real media.
The next two center-pair representations did not reach a usable semantic
candidate. Two standalone images violated the pinned processor's one-image
API. The supported two-frame video returned noncanonical abstention JSON on
static; the palette case was not run. See
`docs/experiments/stage-a-pair-representation-2026-11-01.md`.
The frozen one-field two-frame palette probe returned `same` for both static
and visibly changed palette inputs. Its static arm passed; its palette arm
was semantically rejected. See
`docs/experiments/stage-a-palette-probe-2026-11-01.md`.
The supported single-image side-by-side route also returned `same` for static
and changed-palette inputs and was rejected before real-media inference. See
`docs/experiments/stage-a-palette-composite-2026-11-01.md`.
The owner-coded Qwen3-VL 4B 4-bit MLX acquisition completed with 16/16
independently rehashed files, and a corrected network-denied local load probe
passed. This is installed capability, not a passing semantic successor. See
`docs/experiments/stage-a-qwen3-vl-acquisition-2026-11-01.md`.

The next local milestone ran a preregistered Qwen two-image synthetic gate.
The first static attempt failed on sandboxed atomic trace writing; a separate
static-only diagnostic exposed the exact file permission error. A distinct v2
adapter used the already working exclusive file-write routine. It passed
static `same` and palette-step `changed` once each, with valid trace and
metrics, nominal thermal and no resource stop. This is visual-change
sensitivity only; no real-video semantic candidate passed. See
`docs/experiments/stage-a-qwen-palette-pair-2026-11-01.md`.

The next bounded local milestone tested the existing eleven-field Stage A
observation through Qwen's two-image path. V1 emitted a noncanonical
abstention on static; its palette arm was unexecuted. Pinned xgrammar
explicitly does not support JSON Schema `if`/`then`. A separately frozen
`oneOf` schema passed a local grammar check and made abstention canonical, but
Qwen chose it on both static and palette synthetic inputs. Both eleven-field
treatments are rejected before real-media inference. See the V1 and V2 Qwen
center-semantic experiment records. The first status token favored `ab` over
`obs` in raw and masked scores with no active grammar bias.

A new one-field Qwen center-relation development screen then passed all
three frozen one-shot controls: identical images `same`, palette-only `same`,
and an inspected simple drawn indoor-to-mountain scene change `changed`.
All had valid traces/metrics, nominal thermal state and no resource stop.
This does not establish natural-video event accuracy or artifact detection.
See `docs/experiments/stage-a-qwen-center-relation-2026-11-02.md`.

A separate one-field artifact question passed three synthetic negatives
(static, palette and clean scene change) and an inspected artificial
missing-stripe positive, once each with valid trace/metrics. A deterministic
two-question binder passed its nine-outcome matrix and invalid-payload tests.
The six-case provisional real pilot is now preregistered with exact center
input conversion, class rule and pass/reject criteria before any model
inference. See the Qwen artifact and narrow real-pilot records.

The first serial real-pilot series completed 12/12 offline Qwen requests.
The independent audit rehashed outputs, checked metrics and input lineage,
and applied the frozen binder: 3/6 matches against provisional local/Grok
center judgments. Cases 01, 04 and 06 were false `story_change`; case 03
matched the one proposed change. The candidate is rejected and its
12-request second repeat was unexecuted by protocol. No real artifact
positive was tested. The one-field trace sidecars contain empty `choices`
arrays, so they do not support token-rank claims. See
`docs/experiments/stage-a-qwen-narrow-real-pilot-2026-11-02.md`.

An independent synthetic rotation control kept the same four landmark
tiles and cyclically permuted their positions. The frozen narrow Qwen
relation prompt returned `changed`, failing the `same` expectation. This
supports a view-order confound but is not a causal proof for each natural
false positive. See `docs/experiments/stage-a-qwen-rotation-control-2026-11-02.md`.

A separately frozen cross-view landmark-matching prompt passed four
synthetic controls: static `same`, palette `same`, cyclic view permutation
`same`, and drawn indoor-to-mountain scene change `changed`. The former
narrow prompt failed the same rotation control. This is development evidence;
no fresh real holdout has been inferred. See
`docs/experiments/stage-a-qwen-crossview-relation-2026-11-02.md`.

A fresh six-case, three-source sampled-frame holdout was frozen outside all
exposed center neighborhoods. Its 36 PNGs and two text files passed hash,
mode and shape audit; all QA sheets and center pairs were locally inspected.
Local provisional labels are six no-change centers and remain outside the
model/reviewer snapshot. The cross-view Qwen candidate completed two serial
12-request offline runs: all six classes matched local provisional labels,
and all 12 stdout payloads repeated byte-identically. This is negative-only
feasibility, not Stage A acceptance. The 38-file Grok 4.7 High request used
manifest SHA-256
`329eea642f3c18c65ea040d4db817dcd190e71822e0341aaf2ded62951448d85`.
Cursor CLI account login was restored and verified with payload-free status.
See the cross-view holdout and Qwen real-pilot experiment records.

The owner explicitly authorized Cursor and Claude for this Stage A review.
The one Grok 4.7 High request read all 36 images and returned six center
no-change judgments, all matching the frozen local and Qwen classes. Its
event stream had 46 started and completed read/glob calls, one success
result and no observed scope violation. Claude Opus 5.5 1M first failed
authentication before image reads; login was refreshed, and a corrected
minimal-environment third run read all 36 images through restricted read-only
tools. Claude agreed on five centers and abstained on case 04 because the
nearby motocross rider's position changes. A bounded local 16-frame motion
strip shows continuous riding but does not resolve whether an overtake event
occurred. Keep case 04 disputed, not a forced consensus. The snapshot
rehashes unchanged. See
`docs/experiments/stage-a-crossview-independent-review-2026-11-02.md`.

The frozen relation prompt returned valid `changed` on the exposed Old Ghost
Road hut-to-deck story positive. The known Skiing artifact was already
damaged before center, making the old introduced-damage question unsuitable.
A separately frozen artifact-presence prompt passed four synthetic controls,
one exposed real Skiing positive and six exposed real negatives, all one-shot
with strict JSON, metrics, traces and no resource stop. The independent
11-arm aggregate audit SHA-256 is
`532237fc7d79662110ce1a79cdb43fa80e6a2001c79a8c57d4e10cf2aa65bd4a`.
These are development diagnostics; no fresh positive has passed. See the
exposed story, exposed artifact and artifact-presence experiment records.

## Repository state

- The Stage A error-localization milestone was published at `BinHsu/aegis-360@9f93c4a`; exact-SHA CI passed.
- T7 holds all media, model weights, raw outputs, compiled binaries and build
  scratch. Only source, scripts and path-free aggregate evidence enter Git.
- The active SQLite task ledger is local and gitignored; no delegate is active.

## Verified

- Six diagnostic packets produced only two distinct parsed eleven-field
  objects. Altering artifact priority alone cannot recover the wrong classes.
- The visual center pair at Old Ghost 205.6 seconds changes from confined trail
  to bridge/river; the model called activity and setting unchanged.
- Frozen synthetic guided `static` and `palette_step` arms both passed
  operational gates but emitted identical 405-byte false-artifact JSON, even
  though `static` had six byte-identical images.
- Frozen unguided controls on the same inputs emitted different prose, and the
  static prose recognized no movement. They are not Stage A JSON candidates.
- First-token multimodal readouts had identical 1,023-token text prompt hashes
  but different 49,280-logit hashes. The image change affects model computation
  before guided decoding; top token ID was the same.
- The exact tokenizer/schema probe accepted complete `same`, `changed` and
  `artifact=present` objects through EOS. A local diagnostic measured first
  value-token rankings on both frozen synthetic inputs: 66 bounded trace
  points each, old output byte-identical, legal alternatives visible, raw
  and masked scores equal for legal candidates, bias zone `none`.

Earlier SmolVLM failures, cross-reviews and Qwen load proofs remain in their
experiment records. They are development history, not the present gate.

## Rejected and limitations

- Guided v3 is semantically rejected despite valid JSON and byte-level repeats.
  Do not feed its classes to the planner or tune accuracy on the exposed six.
- The Skiing 200-second human evidence described a coarse progression, not an
  exact center boundary. Its center class needs independent time-scale review.
- Synthetic static/palette failure does not prove the weights ignore images.
  The choice trace localizes model scoring under the frozen prompt and sequence;
  it does not separate prompt, temporal representation and weight effects.
- No fresh positive-class holdout, viewer preference or Stage B gate has
  passed. Sampled RSS is not unified-memory total.
- The six-case agent review found no artifact positive and is not human or
  owner ground truth. The local supervisor had an EOF loop after Grok's final
  result; its exact PID was stopped, the event stream was verified, and a
  synthetic regression test now checks normal EOF closure. No request retried.
- Prompt wording alone did not recover synthetic temporal sensitivity and is
  rejected as a successor treatment. The observed internal transition-support
  contradiction is separate from the predeclared palette failure.
- Neither center-pair treatment supplies valid semantic evidence; the two-frame
  guided output also shows conditional abstention was not enforced by the
  grammar at generation time, though the repo validator caught it.
- A simplified one-field schema/prompt also missed the palette change through
  the two-frame route. Eleven-field output load is not the sole explanation
  for that failure; processor, representation and model effects remain open.
- A supported one-image side-by-side representation also missed the palette
  change. No runtime image capture proves exactly how its pixels appeared
  after model preprocessing; this treatment is rejected without generalizing
  to all visual comparisons.
- Qwen model load does not prove visual-temporal inference or semantic accuracy.
  The first load probe lacked its pinned Metal library and failed before load;
  that failure remains on T7, separate from the passing corrected v2 run.
- The first owner-authorized full-video Cursor Grok request was stopped after the CLI read global skill files outside its frozen snapshot and issued process-control commands. No final model result exists. Source hashes were unchanged. Its metadata and out-of-scope text may have reached the provider.

## Pending

Five centers have local/Qwen/Grok/Claude no-change agreement; case 04 remains
disputed. Both questions passed exposed positives; no fresh positive holdout
exists. Freeze source-diverse centers outside exposed neighborhoods and obtain
independent labels before inference. Stage B stays gated; no push is authorized.

## Next commands

From `~/Documents/aegis-360`:

```sh
python3 scripts/check_handoff.py
```

Identify candidate positive centers outside exposed neighborhoods; freeze
selection and evaluation rules before inference.

## External artifacts

The approved project data root is T7 `aegis-360-items`. Guided diagnostic
status and private media remain in its `build/sga4/` tree. Synthetic sensitivity,
unguided control, first-logit readouts and grammar build products remain in
separate T7 `build/` trees named by their scripts and experiment record.
The frozen full-video input, consumed send manifest and incomplete raw Cursor event stream are under T7 `build/stage-a-full-video-grok-v1/`. Local five-second contact sheets and their hash manifests are under T7 `outputs/stage-a-full-review-contact-v1/`; two-center pairs and local assessment are under T7 `outputs/stage-a-cross-review-v1/`. The completed sampled-frame Grok request, manifest and raw event stream are under T7 `build/stage-a-grok-readonly-images-v1/`.
The diagnostic adapter copy, offline build, raw traces and synthetic run records are under T7 `build/stage-a-guided-choice-trace-v1/`; no media or weights enter Git.
The six-case snapshot, hidden key, local provisional labels, QA sheets, consumed send manifest and raw/recovered Grok result are under T7 `build/stage-a-successor-review-v1/`.
Prompt v2 frozen asset tree and its two rejected synthetic runs are under T7 `build/stage-a-prompt-v2/` and `build/stage-a-prompt-v2-sensitivity/`.
The invalid two-image run is under T7 `build/stage-a-pair-sensitivity-v1/`; the two-frame output and superseding audit are under T7 `build/stage-a-pair-video-sensitivity-v1/`. Their frozen prompts and binaries are separate T7 `build/` trees named in the experiment record.
The one-field prompt and two synthetic outputs are under T7 `build/stage-a-palette-probe-v1/` and `build/stage-a-palette-probe-results-v1/`.
The single-image composite build, frozen prompt and two synthetic outputs are under T7 `build/stage-a-center-pair-composite-adapter-v1/`, `build/stage-a-palette-composite-v1/` and `build/stage-a-palette-composite-results-v1/`.
The verified Qwen model files are under T7 `models/qwen3-vl-4b-instruct-mlx-4bit/`, and the corrected load probe is under `build/stage-a-qwen-load-probe-v2/`. The consumed Claude review snapshot and raw result are under `build/stage-a-claude-qwen-review-v1/` and `build/stage-a-claude-qwen-review-v1-result/`. Upstream and post-load audits are under `build/stage-a-qwen-upstream-content-v1/` and `build/stage-a-qwen-load-audit-v1/`.

## Active agents

No delegated work or background job remains. The invalid full-video Cursor request was interrupted; the separate sampled-frame Cursor request and local contact-sheet job completed.

## Safety and claims

This is error localization, not a passing semantic candidate. A successful
local build or grammar acceptance proves only its bounded contract. The six
known-label packets are diagnostics and cannot serve as a new holdout. Git
history is the archive; this file describes only the latest state.

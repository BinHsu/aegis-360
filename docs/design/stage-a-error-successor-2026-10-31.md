# Stage A semantic error successor (2026-10-31)

## Status and boundary

This is an unsettled experiment design, not an ADR or a model-selection
decision. The guided v3 candidate passed format and repeatability but failed
3/6 known labels. The six diagnostic packets are exposed; no new treatment
may claim generalization from them. See
`../experiments/stage-a-guided-error-localization-2026-10-31.md`.

## Frozen synthetic sensitivity check

Before another real-media inference, run two fresh, separately stored local
synthetic probes using the same pinned v3 adapter, SmolVLM2 weights, prompt,
schema, six-row request shape, 960×540 image size and greedy guided decoder.
Use the existing network-denied T7 synthetic runner's 120-second wall,
5-GiB swap-rise, 8-GiB sampled RSS and serious/critical thermal stops,
private home/temp/cache and numeric MLX sidecar checks. No download occurs.
Each variant uses a new T7 output directory and is invoked at most once.

- `static`: six byte-identical four-color quadrant images, with one fixed
  light rectangle. There is no temporal image change.
- `palette_step`: the same fixed rectangle and geometry; the palette changes
  after row 3, identically across all four quadrants. There is no object or
  viewpoint motion.

Before launch, hash the six images and canonical requests; after launch,
record output byte hashes, strict-validator status, parsed observation values,
wall/swap/RSS/thermal/MLX measures and unexecuted count. This is a
**sensitivity diagnostic**, not an event-accuracy benchmark. A useful
positive observation is that `static` does not claim a temporal change or
artifact, while `palette_step` marks exposure/palette change without
inventing story or capture artifact. If both outputs collapse, the test
shows failure to distinguish these artificial inputs under this prompt and
decoder; it does not prove that weights ignore all images. Any operational
failure stops the experiment without an automatic retry.

## Real-label successor

Separate two target scales that Stage A mixed:

1. **Center event:** the intended label is supported or refuted by rows
   immediately before/after the center. Do not infer it solely from far
   ±15-second context. A new reviewer explicitly records `center_supported`,
   `center_refuted` or `center_unassessable` before assigning a class.
2. **Broad progression:** early and late rows may differ, but an exact center
   is not claimed. Evaluate this separately as a segment/chapter relation,
   not as a center event.

Build a fresh, source-diverse review set from already acquired benchmark media
and exclude all six Stage A centers and their ±30-second neighborhoods.
Select candidate centers deterministically from published signal timelines
and a fixed control lattice before inspecting frames. Keep source/time,
proposal/control role and expected class out of adapter input and reviewer
presentation. An independent human review supplies center support and class
labels with explicit abstention; two reviewers or an adjudication step resolve
disagreement. No agent/model answer may be called owner ground truth. Keep
review PNGs and raw labels on T7; the repo may store only licensed,
path-free hashes, protocol and aggregate findings. Freeze the new treatment,
selection and scoring rule before inference. Balance story, no-change and
artifact cases where supported; report any class with no independently
labelled positive as untested. Pass requires correct class on every eligible
case plus two byte-identical serial runs, operational gates and resource
records; otherwise reject/invalid/inconclusive according to the prior Stage A
precedence. This is a bounded gate, not final generalization. The existing
Stage B protocol remains gated on an eligible Stage A successor.

## Cursor review route

The owner prefers Cursor Grok 4.7 High for an independent review. The CLI
currently reports no login; the app shows an account but an isolated
workspace route was not established. A public-only review brief is staged
locally with a file hash. No private packet, media, weight, untracked file or
prompt has been sent. Use Grok only after verifying the exact account/model,
read-only mode and isolated input scope. Any nonpublic payload needs the
repo's fresh send code bound to its manifest and destination. Its findings
must be independently checked against local evidence.

### Unguided control after the collapsed guided result

The frozen synthetic arms completed operationally but emitted identical wrong
observations, including static frames. Before changing the prompt or model,
run one bounded unguided control per exact synthetic input set using the
previous pinned adapter runtime. Keep request, images, model, prompt and
network-denied T7 environment identical; only decoder changes. Record each
raw output's byte hash/length and whether the outputs differ. The old adapter
is not required to emit closed JSON for this control. Enforce the same 120-s,
5-GiB swap-rise, 8-GiB sampled RSS and serious/critical thermal stops, no
stderr, and fresh output roots. Run each arm once, without retry. If the
unguided outputs differ while guided outputs are identical, inspect grammar
choice bias or guided loop integration before blaming image preparation. If
both paths collapse, inspect vision embeddings and prompt semantics next.
Neither branch proves general model quality or authorizes a class-rule patch.

### First-token multimodal logit control

The two unguided outputs differed and the static arm explicitly described no
motion; both guided outputs remained identical false artifact claims. Before
interpreting this as a grammar bug, measure the model's raw first-next-token
logits immediately after the same `container.prepare(input:)` and
`context.model.prepare(...)` used by the guided loop. Build a separate
network-denied, T7-only readout executable from pinned source without editing
upstream. Feed the *exact existing* static and palette-step synthetic bundles,
verify input/request image hashes, and run each once under the same 120-s,
5-GiB swap-rise, 8-GiB RSS and thermal stops. Record only the SHA-256 of
float32 last-position logits, vocabulary length, top-token ID and hash of
prepared prompt token IDs; no logits or pixels leave T7.

If prompt-token hashes match and logit hashes differ, the image path affects
first-token model computation; focus the next investigation on how the guided
grammar selects enum values and on prompt semantics. If logits match, inspect
the model's vision-feature merge and preprocessing before any prompt change.
An operational failure or mismatched text prompt is inconclusive. This is a
model-path diagnostic, not a Stage A semantic pass, and it does not rerun
private diagnostic packets.

### Exact grammar alternative reachability

The first-token logits differ but the guided outputs collapse. Before changing
prompt wording or decoder policy, compile the existing tokenizer grammar probe
against the frozen schema and installed model tokenizer. Check three complete
objects independently: the previously accepted no-change observation, one
with `activity_relation=changed`, `setting_relation=changed` and
`transition_support=supports`, and one with
`capture_or_projection_artifact=present`. Each must be admitted token by token
through EOS. This is a model-free reachability check, not a ranking test. If
all are accepted, grammar exclusion does not explain the collapse; inspect
guided candidate rankings and prompt semantics next. If an alternative is
rejected, localize its first rejected token before interpreting model choice.

All three complete alternatives passed the exact tokenizer/schema probe on
2026-10-31. The next bounded diagnostic is a read-only trace of the guided
decoder's legal-token rankings at the first discriminating value token in
each field, on the already frozen static and palette-step synthetic bundles.
Record token IDs, decoded token fragments, raw and masked scores, the applied
bias zone, and whether fast-forward forced any surrounding tokens. Do not
log raw frames, full logits, credentials or private packet output. A ranking
trace can locate selection behavior, but it is not an accuracy gate.

The 2026-11-01 trace completed on both frozen synthetic bundles. The checked
first value-token alternatives were legal, raw and masked scores matched, and
no bias was active. Both runs reproduced the old JSON byte for byte. The
model's conditional scores favored `present` for capture artifact even on
six byte-identical static images. See
`../experiments/stage-a-guided-choice-trace-2026-11-01.md`. This closes the
grammar-exclusion branch of diagnosis, but leaves prompt wording, temporal
representation and weight behavior to distinguish before selecting a successor.

### Frozen center-focused prompt v2 diagnostic

The next single candidate changes only the prompt text. It keeps the same
eleven-field schema, tokenizer, model weights, guided loop, six-row image
representation and class derivation. The new prompt is
`../../prompts/sparse-story-stage-a-v2/prompt.txt` (SHA-256
`a5a18278fa9b65e3884f2cfb8999bec467e56a2d158c559bf466fecc23659a8a`).
It tells the observer to decide activity/setting at the immediate row-3/4
center pair, use far rows as context only, and mark capture artifact only for
visible image corruption at the center. These changes target the measured
false-artifact preference and the old prompt's broad early/late relation.

Before any fresh real-media inference, run this exact prompt once on each
frozen synthetic `static` and `palette_step` bundle with the same bounded
network-denied local model runner. Predeclared useful behavior: `static`
reports same activity/setting and absent viewpoint, foreground, exposure and
artifact; `palette_step` reports same activity/setting, exposure present and
artifact absent. Both must yield valid closed JSON and operational metrics.
If either fails, reject this treatment without adjusting it on the six new
review cases. Passing these controls would only admit a frozen bounded
real-media evaluation, not prove Stage A accuracy.

Prompt v2 failed the predeclared palette-step predicate on 2026-11-01 despite
an operationally valid run; both outputs were identical. It is rejected for
successor inference. See
`../experiments/stage-a-center-prompt-v2-sensitivity-2026-11-01.md`. The next
unsettled test is a center-only image representation using rows 3 and 4,
while preserving the same weights and schema. This must be frozen and checked
on synthetic inputs before reading the six new real-media labels into model
development.

### Frozen two-image center-pair diagnostic

One new representation candidate uses only row 3 (immediately before) and
row 4 (immediately after) from each existing six-row packet, passed as two
ordered images in one user message. It keeps the same PNG pixels for those
rows, weights, eleven-field schema, guided decoder and class derivation. The
paired prompt is `../../prompts/sparse-story-stage-a-pair-v1/prompt.txt`
(SHA-256 `637ce56741bee52b0c9300f8e07a6810e0ef95d83ab1ee0bcefe2b3dd332593b`).
This is a center-event diagnostic only; broad progression from far images is
outside its input by design.

Freeze the adapter and prompt before inference. Run exactly one static and one
palette-step synthetic check from the previously frozen six-image bundles,
using only their rows 3/4. Predeclared useful behavior for both: valid JSON,
same activity and setting, `transition_support=contradicts`, and absent
viewpoint, foreground and capture artifact. Static exposure must be absent;
palette-step exposure must be present. Apply the same bounded local resource
stops and report unexecuted cases. Failure rejects this pair treatment before
real media; passing only permits a frozen real-media pilot, not Stage A passage.

The two-standalone-image candidate was invalid on its first `static` invocation:
the pinned SmolVLM2 processor accepts one image or one video, not two images.
The adapter exited 3 without JSON, and `palette_step` was not run. This is a
representation API boundary, not a model judgment. The failure and its
unexecuted case remain in the experiment record.

### Frozen two-frame video recovery

The supported replacement carries the same row-3/4 PNG pixels as a two-frame
local video at ordinal timestamps 0 and 1, target frame count 2. It changes
only that media binding and the prompt's word “images” to “frames”; weights,
schema, guided loop and class derivation remain pinned. The replacement prompt
is `../../prompts/sparse-story-stage-a-pair-video-v1/prompt.txt` (SHA-256
`8e2652ef498d3900c8f6be036ce7751b481ce12ab68505bf7b1e0d17500ca8a0`).
Run one static and one palette-step synthetic invocation, with the same
predeclared value predicates and resource stops above. An operational failure
halts this version without automatic retry; a semantic failure rejects it
before fresh real media. Record any unexecuted case.

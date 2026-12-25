# Independence-only observer candidate and factorial diagnostic

The first redesign is rejected before inference; see
`../experiments/stage-a-observer-review-761-v1.json`. Grok's missing mixed-control
finding is accepted. Its claim that fixed occlusion implies changed occlusion
is corrected from the actual images. There is no outcome disagreement to arbitrate.

## Candidate and scope

`prompts/stage-a-observer-independence-v1/prompt.txt` adds only three sentences
asking for independent judgments and allowing simultaneous changes. It adds no
new definitions, examples, case labels, binder knowledge or prescribed answers.
Original schema, binder, decoder, labels and resource limits remain fixed.
Prompt ambiguity is not established as the cause of the prior model failure.
Even a successful new candidate would show performance on exposed diagnostics,
not isolate the causal mechanism or establish generalization.

## Control repair

Do not run the rejected ten-call pilot. Its no-redraw restriction still applies
to its images and results. Original static/scene PNGs and labels remain unchanged.
For a separately identified diagnostic, retain exactly the original foreground
and background artwork and translate the foreground layer horizontally by 48
pixels without clipping. Cross that translation with the original background
replacement. This produces four factor combinations without a third scene drawing
or a newly invented object. These are new derived diagnostic inputs, not the old
test set or a holdout. Never substitute them for the six original labels.

The retained generator must reproduce both original PNGs byte-for-byte before
derivation; zero translation must reproduce each original's pixels. Verify the
shifted layer stays within its tile and that non-foreground background pixels stay
fixed. Source and image hashes, Pillow version, construction and exact transformation
are recorded before any model review. A unit regression detects a no-op transform,
cross-tile mistakes, clipping and unintended background edits.

The author proposes same activity and anonymous participant composition in all
four cases, changed setting only in the two background replacements, foreground
present only in the two translations, and other nuisance fields absent. The mixed
case must retain BOTH setting changed and foreground present, yielding abstain under
the unchanged binder. That case rejects a rule that suppresses foreground evidence
whenever setting changes. These expectations are hypotheses until blind validation;
do not rewrite them to match review/model output. The old static/scene vectors are
preserved exactly, including no transition-support requirement for static.

## Next executable dependency

Freeze author vectors privately. Prepare ONE fresh Grok request with the original
observer instructions and eight before/after PNGs, opaque case IDs, no author vectors,
construction, candidate prompt, binder or prior results. Each before image represents
the identical three early rows, and each after image the identical three late rows.
This two-image presentation is a semantic oracle check only, not a six-image adapter
receipt or runtime proof. A new exact snapshot send code is required before disclosure.
Any vector mismatch or ambiguous comparison rejects this diagnostic as an oracle;
stop and retain the result without redrawing, tuning or silently relabeling.

If blind vectors agree, freeze the runtime runner and bounded schedule before any
local inference. These four cases are only the foreground interaction prerequisite;
viewpoint-positive, artifact, palette, unreadable, activity-change, original smoke
and the two six-label acceptance runs remain necessary. No Stage A admission follows
from this subset. No new model, acquisition, paid API or production integration.

## Must still work after this change

| Behavior | Required evidence |
| --- | --- |
| Original labels/images | Retained hashes and original static/scene vectors unchanged |
| Schema/binder/grammar | Exact protected hashes and existing regression checks |
| Canonical abstention | Existing tests; both status branches remain legal |
| Foreground sensitivity | Foreground-only AND mixed cases retain positive field, not merely class agreement |
| Static and setting recognition | Negative and background-only cases preserve original vectors |
| Input isolation/resource stops | Existing native launcher and five probes before model execution |
| Stage A | Remaining gates explicitly unexecuted until their prerequisites exist |

No model inference or new outbound review has executed at preparation time.

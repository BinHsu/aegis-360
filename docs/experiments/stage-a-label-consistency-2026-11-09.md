# Stage A label consistency audit — 2026-11-09

## Question

Does the existing relation evidence apply the same meaning of underlying
place or activity to RS-25 and GOES-S? This audit is diagnostic: previous
Qwen answers are already exposed and cannot become fresh holdout evidence.

## Procedure fixed before new reviewer calls

One tool-free Claude Opus 5.5 methods review receives a generic evaluation
question, no repository files or video labels. Five Grok 4.7 High direct-image
requests then inspect RS-25 ranked cases 01/02/03 and GOES-S cases 02/03.
Each gets the same question, four frozen images, and no Qwen answer or old
label. Ask for shared static landmarks, place/activity before and after,
explicit evidence, and ambiguity. Same ongoing event alone is insufficient
to establish same place; camera relocation alone is insufficient to establish
a different semantic place. Unresolved relocation becomes unclear. These
instructions clarify the review target; they do not change the Qwen prompt.
No Qwen inference or tuning is performed in this audit.

## Method review

Claude completed successfully with model usage identifying `claude-opus-5-5`.
Its useful recommendation is to record SAME, DIFF-ACTIVITY, DIFF-PLACE,
and RELOCATED separately before mapping to binary model labels. Unresolved
relocation belongs outside the primary accuracy gate, with exclusion counts
reported. Repeated calls measure stability and movie-level samples remain
correlated. Its proposed 25 sources per class and statistical thresholds are
recommendations, not adopted project requirements. A feasibility diagnostic
must not silently become a population accuracy claim.

## Artifacts

The five request manifests and raw Grok responses are in the configured
external data root under `build/stage-a-label-consistency-nov09/`.
The methods prompt/result are retained in the `claude-methods/` subdirectory. No private
repository content was sent in the generic methods request.

## Result

All five requests completed with no tools, valid JSON, matching request/image
hashes and no retries. The audit script passed. Grok returned unclear,
unclear, same, changed, changed respectively. Main-agent visual inspection
retains the two GOES-S changes as supported immediate functional-place
changes. It rejects RS-25 case 03's `same` as a scored center label: the
after image is fully obscured and Grok explicitly relied on late context.
That case remains unassessable. RS-25 case 01 is likewise unassessable.
RS-25 case 02 has shared towers, tree line and firing but different near
functional zones; its semantic-place granularity remains ambiguous.

The earlier statement that Qwen's RS-25 `same` was demonstrably correct is
withdrawn. Its observed output is unchanged; neither correct nor incorrect
is scored without a stable label. GOES-S's two outputs remain positive
diagnostics from one source, not new independent evidence from this audit.
The audit catches a real reviewer error: later context was used to fill in
an unreadable center. Reviewer completion alone is insufficient.

For the next holdout, freeze separate visible-place, visible-activity,
shared-landmark and assessability fields before the binary label. Disjoint
functional scenes with clear place evidence can be positive even inside a
larger facility. Pure rotation with matched landmarks and activity is same.
Unresolved relocation and obscured centers are excluded with explicit counts.
No post-Qwen relabeling is permitted for scored cases. These are evaluation
rules, not a modification of the product's director or its frozen prompt.

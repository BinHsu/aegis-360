# Stage A observer redesign: one prompt-only candidate

## Authority and question

On 2026-12-07 the owner approved redesigning the observer prompt/adapter while
preserving the original schema, binder, six known labels and acceptance thresholds.
This supersedes the previous terminal stop for further configuration trials, not
the rejection of any prior candidate. No acquisition, publication or new external
LLM disclosure follows from this approval.

Question: does explicitly separating the evidence required by nuisance fields
correct their conflation with setting changes without suppressing actual nuisances?
The repaired 4B scene output says setting changed, viewpoint present and foreground
rearrangement present; the unchanged binder abstains. Its stdout is byte-identical
to the prior uncorrected output. Prompt ambiguity is a hypothesis, not a proven cause.

## Concrete candidate

`prompts/stage-a-observer-evidence-v1/prompt.txt` preserves the complete original prompt
and adds one paragraph defining nuisance evidence and independent judgments.
It requires affirmative evidence for both presence and absence, retaining unclear
when a comparison is inconclusive. No examples, case names, labels, timestamps,
benchmark identities or binder rules appear in the observer prompt.
The original schema is copied byte-for-byte. Reuse the corrected 4B runtime,
processor, compiled grammar, six image roles and deterministic generation without
rebuilding. No decoder bias, status forcing or postprocessing of model answers.

## Ordered execution and stops

1. Freeze this candidate, protected-file hashes and proposed diagnostic sources.
   Obtain bounded Grok text review of the exact proposal. Claude is reserved for
   a substantive disagreement requiring reasoned adjudication. New outbound text
   needs a fresh manifest-bound send code under the owner's current policy.
2. Before inference, inspect existing rotation/artifact/palette fixtures and their
   generator provenance, freeze nuisance field expectations, and implement runner
   lineage for the new prompt. Do not regenerate or redraw images. If a control
   cannot distinguish its intended nuisance, record that limitation and stop this
   pilot rather than treating class-only agreement as field correctness.
3. Reuse the independently reviewed occlusion static/scene pair, plus rotation,
   artifact and palette from `stage-a-qwen-six-row-cache-controls-v1`. These older
   nuisance controls have author labels, not independent blind certification.
   Run five isolation probes first. Execute static, scene, rotation, artifact,
   palette once each, stopping on first failure; repeat the five only if all pass.
   Require frozen class and field agreement and exact stdout bytes on repeats.
   Maximum ten inference calls, no automatic retry or prompt revision in this pilot.
4. On success, freeze remaining smoke and original six-label acceptance separately;
   do not infer Stage A success from synthetic controls. On failure, retain all
   evidence and review the specific result before proposing another candidate.

Native limits remain 120 seconds, 8 GiB sampled RSS, 5 GiB host swap increase and
stop on serious/critical thermal state. Controller hashing overhead is additional.
Use the existing restricted launcher, read-only manifests and pre/post checks.
No external media, new model or paid API. Runtime/prompt staging stays under the
approved external data root. Local candidate development is not a holdout result:
all six original labels and synthetic diagnostics are exposed.

## Must still work after this change

| Existing behavior | Discriminating observation required |
| --- | --- |
| Fixed output contract | Original schema bytes, grammar compiler hash and binder hash unchanged; existing grammar/binder tests pass |
| Canonical abstention | Existing canonical/noncanonical regression tests pass; both status branches remain legal |
| Static recognition | Existing static class and all frozen fields pass twice with identical stdout |
| Nuisance recognition | Rotation viewpoint, artifact defect and palette exposure positives remain present; class-only success is insufficient |
| Semantic recognition | Existing occlusion scene class and every frozen field pass twice |
| Input lineage | Six image hashes, ordering, roles and decoded new prompt receipt match exactly |
| Offline isolation | Five existing probes and each run's postcheck/owned-process cleanup pass |
| Original acceptance | Same six labels, two identical runs and original thresholds; unexecuted until prerequisites pass |

Only the reference M4 Mac is in scope. No other-machine or sustained-performance
claim is made. No model inference has yet run with this candidate.

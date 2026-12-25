# Prospective visible-state observer diagnostic

Authority: ADR 0012, accepted 2026-12-09 with mandatory decision-level regression review.

Use `prompts/stage-a-visible-state-v1/` and
`stage-a-visible-state-freeze-v1.json`. Reuse the exact four factorial states;
no acquisition, drawing, model change, schema/binder change or old-run rescoring.
The translated mixed case now prospectively expects viewpoint unclear because
neither background nor foreground supplies a stationary anchor. This changes only
the new contract's expectation; Grok542's rejected freeze remains immutable.

## Ordered gates

1. Freeze prompt, ADR, unchanged images and complete author vectors before review.
2. Obtain one blind Grok observation of the four before/after pairs with the new
   observer text, no author vectors, construction, ADR rationale or prior results.
   New exact outbound snapshot/code required. No automatic retry.
3. Compare every frozen field and derived class. A mismatch preserves rejection
   and triggers root-cause analysis including ADR 0012 itself. Do not silently
   change expectations or ask models repeatedly until agreement.
4. Only after control eligibility, freeze a local restricted-runner schedule with
   input/prompt receipts and resource/isolation checks. No local inference has yet
   been authorized by a passing gate; the overall engineering task remains authorized.
5. Viewpoint-positive, artifact, palette, unreadable, activity-change and natural
   counterexample coverage remain unresolved. This subset cannot unlock final
   Stage A passage. Original six labels still need twice-identical runs and all
   remaining smoke/lineage/isolation/resource prerequisites.

## Required result record, on success or failure

- Contract compliance: actual fields/classes versus the prospective frozen vectors.
- Decision as root cause: assess all three ADR assumptions, not only model behavior.
- Independent evidence: distinguish construction facts, blind judgments and natural
  labels; author-derived expectations are not independent validation of their policy.
- Counterfactual comparison: where informative, apply alternative interpretations
  to copies of retained fields with the original binder; never call these new predictions.
- Missing coverage: camera-mounted anchors, tracked subjects under camera movement,
  and translation carrying genuine event meaning remain untested by these drawings.
- Reopen recommendation: retain the decision with explicit limitations, or return
  a concrete evidence-backed superseding proposal to the owner. Do not implement
  a policy change solely to improve exposed-case scores.

## Must still work after this change

Protected schema/binder hashes and all original labels remain unchanged. Keep both
status branches and canonical abstention legal. A visible viewpoint change can
still be present; absence of a stationary anchor is not an automatic absent.
Foreground-only and mixed changes must retain positive foreground evidence. Preserve
every prior raw result and rejected audit. New semantic behavior, native runs and
natural-footage effectiveness are all unverified at preparation time; only the M4
reference host is in scope. Existing unit tests do not establish these semantics.

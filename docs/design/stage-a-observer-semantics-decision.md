# Proposed observer semantics: owner decision required

Status: Owner accepted the recommended package on 2026-12-09, with an explicit
requirement to revisit the decision itself during regression/root-cause analysis.
Current authority: [ADR 0012](../adr/0012-visible-state-observer-semantics.md).
The proposal and alternative below retain the grounds of that choice; acceptance
does not establish implementation correctness or natural-footage accuracy.

## Decision requested

Should the observer describe visible state changes, or require evidence sufficient
to establish physical camera behavior when the surrounding setting is replaced?
The original prompt asks for viewpoint_change while forbidding camera-geometry
inference. Neither its text nor ADR 0010 resolves the absence standard. The original
binder requires viewpoint absent before any story_change, making this consequential.

## Recommended package: visible-state observations

1. **Foreground reference frame:** Use image coordinates. A visible foreground
   arrangement moving within the image is present; unchanged foreground shapes at
   unchanged coordinates do not become a rearrangement solely because background
   content changes. This does not infer person identity across rows.
2. **Activity and participant configuration:** Activity means the visible action
   type/state, not every positional displacement. Participant configuration means
   anonymous count, pose and relative arrangement, not the group's absolute screen
   position. Pure translation alone does not change either; foreground_rearrangement
   separately records the position change. Other visible evidence can still change them.
3. **Viewpoint absence:** Interpret this as a supported visual observation, not proof
   of physical camera immobility. An interpretable foreground anchor with unchanged
   image position, scale and perspective may support absent even when background
   content is replaced, provided no conflicting viewpoint evidence is visible.
   If no such stable anchor exists, or evidence conflicts, keep unclear. A setting
   change alone never forces another field absent. Multiple changes may coexist.

This package permits background-only D to be assessed as a story change under the
unchanged binder, if the observer supplies the requisite evidence. It does not force
that model output. It does not guarantee any original Stage A label will pass.
The translated mixed case has no identical stationary foreground anchor, so its
viewpoint judgment must not be inherited from the unshifted background-only case.

## Stricter alternative

Adopt the first two definitions but require a persistent background/world reference
to mark viewpoint absent. A full background replacement without such a reference
stays unclear; the current binder therefore abstains even if the new setting is
visually obvious. This is a different intended behavior, not a model-performance
repair. Choosing it would require a further explicit decision about the conflicting
diagnostic expectations; do not change the six original labels or binder silently.

## Must still work after this change

| Existing behavior | Required observation after approval and implementation |
| --- | --- |
| Frozen contracts | Original schema/binder hashes and six-label acceptance policy unchanged |
| Failure provenance | Every old raw result, vector and rejected audit retained; no rescoring |
| True nuisance detection | Positive and mixed-case foreground/viewpoint evidence cannot be suppressed merely by a changed setting |
| Honest uncertainty | No stable anchor or conflicting evidence still permits unclear/canonical abstention |
| Static and semantic states | Prospective field-level gates and exact repeats, not class-only agreement |
| Automatic product execution | Owner selects or revises policy; no per-event approval in the product |
| Original Stage A | Remaining prerequisites, smoke and twice-identical six-label acceptance remain mandatory |

All post-implementation behavior remains unverified. Only the M4 reference environment
is in scope. The accepted choice is implemented prospectively in
`prompts/stage-a-visible-state-v1/`; protocol and decision-level regression review
are in `../experiments/stage-a-visible-state-v1-protocol.md`. No automatic passage,
new model or redraw follows from acceptance.

# ADR 0012: Visible-state observer semantics with decision-level regression review

Status: Accepted, revisable on evidence
Date: 2026-12-09

## Context

ADR 0010 permits bounded semantic observation, not camera-geometry inference.
Grok542 and Claude842 exposed both reviewer errors and ambiguity in foreground
reference frame, activity/configuration granularity and viewpoint absence.
The factorial gate remains rejected. Offline analysis shows that viewpoint
uncertainty independently prevents the background-only story class.

The owner accepted the visible-state proposal, explicitly requiring future
regression analysis to consider this decision itself as a possible root cause.
Approval selects an operational contract; it is not evidence of perceptual
accuracy or proof that the contract is suitable for all natural footage.

## Decision

1. Foreground rearrangement uses image coordinates. Moving visible foreground
   within the image is present; replacing only background content does not by
   itself move unchanged foreground.
2. Activity means visible action type/state. Participant configuration means
   anonymous count, pose and relative arrangement. Pure translation alone changes
   neither; foreground_rearrangement records the position change. Do not infer
   person identity or correspondence across rows.
3. Viewpoint absence is a supported visible-state judgment, not proof of physical
   camera immobility. An interpretable anchor with unchanged image position,
   scale and perspective may support absent despite replaced background, provided
   no conflicting viewpoint evidence exists. Without a stable anchor or with
   conflicting evidence, keep unclear. Setting change never forces other fields
   absent; multiple changes can coexist.

Preserve schema, binder, six original Stage A labels and acceptance thresholds.
Implement only in a new versioned prompt/diagnostic contract. Never rescore old
observations or relabel old failures under this decision.

## Regression review must test the decision itself

Every subsequent observer experiment records this ADR and its exact prompt version.
At any failed prerequisite, six-label miss, natural-footage regression, unexplained
abstention, or apparent success contradicted by independent evidence, examine these
hypotheses alongside input, oracle, model, decoder and binder defects:

| Assumption | Evidence that could challenge it |
| --- | --- |
| Image-coordinate foreground captures useful nuisance semantics | Camera-coupled image motion or scene-relative changes systematically misclassify semantic events |
| Pure translation preserves activity/configuration | Independently labeled events depend on movement or absolute composition removed by this abstraction |
| Stable apparent anchor supports viewpoint absence | A tracked subject or camera-mounted foreground stays stable while independently established viewpoint change makes the story judgment wrong |

Retain inputs, frozen expectations, raw fields, derived class and version hashes.
Trace the first divergence. Separately report contract compliance and whether the
contract itself predicts the desired result on independent evidence. Passing the
first is not proof of the second. Counterfactual binder analysis uses copies of
retained outputs and is explicitly hypothetical. Do not assume the model is wrong
simply because it disagrees with this ADR.

Synthetic controls and exposed six labels cannot alone validate the policy.
Record missing natural/adversarial coverage even on apparent success. If evidence
implicates this decision, stop scope expansion and present the evidence plus a
concrete revised proposal to the owner. Supersede this ADR explicitly after that
decision, preserving its grounds. Never silently loosen thresholds, change labels
or tune prompts solely to protect this assumption.

## Must still work after this change

| Behavior | Required observation |
| --- | --- |
| Original contracts/failures | Protected schema/binder/labels and retained rejected audits |
| True nuisance and mixed changes | Positive/mixed fields pass, not just final classes |
| Honest uncertainty | Missing/conflicting anchors retain unclear and canonical abstention |
| Decision falsifiability | Each report assesses decision-level causes, independent evidence and missing coverage |
| Automatic execution | Owner selects/revises policy, never approves each video event |
| Stage A | Remaining prerequisites and two identical six-label runs remain mandatory |

Only the reference M4 environment is required. Post-implementation behavior and
natural-footage effectiveness are unverified when this ADR is accepted.

## Alternatives and evidence

The stricter persistent-world-reference standard is not selected. It remains a
legitimate comparison if stable-anchor assumptions fail; it is not disproven.
Unconditional absent defaults and repeated model queries until agreement are rejected.

See [proposal](../design/stage-a-observer-semantics-decision.md),
[adjudication](../experiments/stage-a-factorial-adjudication-842.md) and
[sensitivity](../experiments/stage-a-factorial-sensitivity-842.json).

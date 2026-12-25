# Visible-state blind review 355: retained rejection

## Measured result

The sole authorized Grok 4.7 High request completed in 232.9 seconds with no tool
events or reported error. Authorization 355 is consumed. Recovery inspected the
existing result; it did not rerun the request. The exact request, destination binding,
runner, eight PNG blocks, prompt, ADR, schema, binder and prospective/parent freeze
hashes match retained preflight evidence.

`stage-a-visible-state-blind-result-355.json` retains all eleven raw fields per case,
the exact mismatches and provenance hashes. All four derived classes match, but only
three complete frozen vectors match. The diagnostic therefore remains **rejected**.

| Case | Field verdict | Derived class |
| --- | --- | --- |
| A: background replacement and translated foreground | Reject: participant configuration changed rather than same; viewpoint present rather than unclear | abstain, matching expected class |
| B: static | Pass on every frozen field | no_semantic_change |
| C: foreground translation only | Pass on every frozen field | no_semantic_change |
| D: background replacement only | Pass on every frozen field | story_change |

B and C have no frozen transition-support requirement, as declared before the
review; their returned values are retained, not silently scored as new requirements.
There were zero local model calls and no original six-label acceptance runs.

## Contract compliance versus validity of ADR 0012

The four unique images were opened and inspected during recovery. A retains visible
participant count, pose and person-to-table arrangement while the foreground shifts
right and the background changes. Under the accepted pure-translation definition,
the participant configuration answer does not match the operational contract.
The pair supplies no stationary foreground or persistent background reference;
viewpoint present is stronger than the frozen unclear expectation. Two sparse
images do not establish the physical camera explanation of the visible shift.

This identifies a disagreement with the contract, not its cause. The single response
has no explanation; perception error, cross-case/context interference and remaining
interpretation ambiguity cannot be separated from its categorical fields. C passing
and A failing is compatible with a mixed-change interaction, but does not prove it.
Do not diagnose decoder, transport or model incapacity from this observation alone.

The result does not independently validate or disprove the three ADR assumptions:

| Assumption | Assessment from this packet |
| --- | --- |
| Image-coordinate foreground captures useful nuisance semantics | Positive foreground is retained in A/C and absent in B/D. This is compliance on authored drawings, not evidence of usefulness on natural events. |
| Translation preserves activity/configuration | Activity is same in all four; configuration matches C but disagrees in A. This warrants examining both interpretation and the abstraction, not changing the expected answer after seeing output. |
| Stable anchor supports viewpoint absence | D matches absent, while A disagrees with unclear. No camera-mounted or tracked-subject counterexample is supplied, so the absence standard's real-world validity remains unresolved. |

The independent evidence is the blind model response, not independent natural-event
ground truth. Construction and author expectations establish what was transformed;
they do not validate the chosen policy's utility. Four repeated identical cardinal
panels also limit physical-viewpoint interpretation. Prior Claude842 already
addressed the underlying ambiguity; another call merely to seek agreement is not
a justified next experiment.

## Offline counterfactuals and verification

All four combinations of replacing A's two disputed fields with their frozen author
values still derive abstain under the unchanged binder, because foreground remains
present. These hypothetical substitutions are recorded in the result JSON. They do
not repair field agreement or authorize class-only passage. Changing expected values
would conceal the exact regression the full-vector gate was designed to expose.

The 32 focused receipt/grammar/pixel/prerequisite/approval/transform/audit tests pass,
zero skipped. The audit tests include deliberate setting-conditioned suppression,
ambiguous fields with unchanged final class, duplicate keys and missing cases.
Old freezes and raw results remain unchanged. Unit tests establish neither semantic
accuracy nor native performance under the new prompt.

## Decision and next action

Keep the diagnostic rejected. Do not launch the local four-case prerequisite,
relax its field gate, redraw inputs or retry an external model to obtain agreement.
No evidence here alone justifies superseding ADR 0012, but its causal role remains
open exactly as required by the owner.

The next engineering proposal should address validation methodology: whether one
model's full-vector agreement is a suitable eligibility prerequisite when the
accepted definitions and constructed evidence disagree with that model. Compare
that gate's purpose with a prospective, evidence-backed validation method, while
preserving this rejection and all six original acceptance labels/thresholds. Do not
implement a class-only shortcut. A material change to the accepted semantic decision
must return to the owner; any new cross-provider request needs a prepared manifest
and fresh authorization. No new call is necessary merely to document this result.

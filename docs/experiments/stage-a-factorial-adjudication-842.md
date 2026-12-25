# Reasoned adjudication of the factorial gate

## Execution and decision

The single authorized Claude Opus 5.5 firstParty subscription request completed
in 98.9 seconds, with no tools available or used, exit zero and a successful final
result. Reported notional cost was USD 0.3063058, below the USD 2 cap; no paid API
route was used. Four exact image states and the frozen evidence packet were supplied
through stream-JSON image blocks. No retry or local-model inference occurred.

The decision is **retain the rejected gate**. Adjudication attributes the conflict
to both unsupported reviewer judgments and underdefined observer semantics. It does
not validate all author vectors, create ground truth or rehabilitate the candidate.

## Verified rulings

| Dispute | Evidence and adopted conclusion |
| --- | --- |
| Background-only D foreground/activity/configuration | Identical foreground pixels, posture and coordinates do not visibly establish those changes. Grok's affirmative change claims are unsupported. |
| Translation C and mixed A activity | Position changes while pose and person-to-table relationship remain fixed. This supports unchanged activity type; the original prompt never defines that granularity. |
| Translation C/A participant configuration | The prompt's anonymous composition phrase does not specify whether frame position counts. Both readings remain possible; binder accepts either when foreground is present and activity/setting are same. |
| A/D viewpoint | Full background replacement removes a persistent background reference. Identical foreground supports visual stability, but does not prove physical camera immobility. Choosing what absent means is a policy decision. |
| Prior/new Grok D disagreement | Original image states match, but packet/session presentation differs. Context interference is a hypothesis, not demonstrated cause or proof of random instability. |

The adjudicator describes the figure as seated. That is not needed for any conclusion;
the verified property is unchanged visible pose. Its summary says A's rejection is
only in underdetermined fields, but A also has an activity mismatch that its own table
classifies as unsupported. Preserve that distinction instead of copying the summary.
Its warning about repeated identical cardinal panels is a construction limitation,
not evidence that the existing artifact label should be changed.

## Offline sensitivity result

`stage-a-factorial-sensitivity-842.json` enumerates all 29 subsets of disputed
fields, substituting only the already recorded author values into copies of the
retained observations. It uses the original hash-verified binder and leaves the
audit bytes unchanged. These are counterfactuals, not revised predictions or labels.

| Case | Actual derived class | Minimal hypothetical substitutions reaching author class |
| --- | --- | --- |
| A mixed | abstain | None; class already agrees, field gate still rejects |
| B static | no_semantic_change | None; frozen vector matches |
| C foreground-only | abstain | activity_relation alone |
| D background-only | abstain | foreground_rearrangement AND viewpoint_change together |

Changing D foreground alone does not repair its class; viewpoint unclear still
blocks story_change. Changing participant configuration alone cannot repair C.
This verifies the consequential part of the adjudication against actual code.

## Owner decision

The proposed operational definitions and stricter alternative are recorded in
`../design/stage-a-observer-semantics-decision.md`. They remain unaccepted. Prompt,
schema, binder, all original six labels and frozen diagnostic records remain as
they were before adjudication. No further model call, redraw or post-hoc relabel
is justified merely by this verdict.

After a decision, a versioned observer contract and new prospective diagnostic
freeze can be prepared using the retained images. Failed v1 results remain failed;
new definitions cannot retroactively rescore them. Remaining Stage A prerequisites
and six-label acceptance are still unexecuted for either new prompt candidate.

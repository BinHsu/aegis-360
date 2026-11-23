# Model-free Stage A conditional grammar repair

## Problem and scope

The pinned Qwen 8B static diagnostic emitted noncanonical abstention. The
original schema already requires canonical fields through `if`/`then`, and its
unchanged validator correctly rejected the output. The pinned XGrammar
converter explicitly lists those keywords as unsupported. The failed inference
remains rejected; scene inference was skipped.

A closed compiler accepts only the exact original schema hash and emits a
union of two object schemas: `observed` with the original enum constraints,
or canonical `abstain`. Both status choices remain legal. It preserves field
order and does not change the observer prompt, schema file, binder or logits.

## Must still work after this change

- Original prompt, schema, binder and historical runtime freezes remain intact.
- Every observed enum alternative and canonical abstention remain expressible.
  Native replay and exhaustive finite-language comparison establish this below.
- Existing image/role receipt and semantic tests remain green.
- No new dependency, networked inference, model acquisition or model sweep.
- Neural generation and KV-cache integration remain untested by these probes.

## Measured verification

The first harness stopped because pinned XGrammar v0.1.30 lacks `Fork()`.
The second stopped on an unsupported post-EOS mask query. Neither counted as
a pass. Their source snapshots, binaries and logs remain on T7. Version 3 uses
supported rollback and obtains termination from `commitToken`; every case
must restore the original initial mask.

Version 3 completed 134 native replays, covering 67 cases on both original
and compiled grammars, in 2.731 seconds. The original grammar accepts the
exact invalid 8B output; the compiled grammar rejects it. Canonical abstention,
every observed enum value, and structural negative cases behave as expected.
All 118,098 finite enum combinations match the unchanged validator, with
59,050 legal objects. A whitespace-only schema mutation is refused.

The separate fast-forward harness consumes the real forced-token spans,
reconciles decoded output after each commit, and checks rollback. ASCII and
remaining-suffix BPE drivers completed 280 checks over 70 cases in 10.681
seconds. These include exact retained 4B role-static, occlusion-static and
scene outputs. Grammar validity does not reverse the scene's semantic rejection.
Both status branches remain reachable. No weights were loaded or network used.

Five portable tests cover finite-language equivalence, closed shape/values,
removal of a legal observed option, relaxed abstention, and an audit that
incorrectly accepts an extra field. All pass; zero skips.

## Independent review

Grok reviewed the 8B failure in 106.8 seconds and supported model-free repair.
Its later ablation suggestion inferred absence of visual conditioning from an
unchanged argmax. A 50.0-second clarification accepted the correction: a logit
gap can change without crossing zero. It withdrew the ablation because no
next decision depended on it. No Claude escalation was needed for that issue.

A separate 223.0-second Grok code/results review accepted the compiler but
found an audit gap: old structural-invalid cases were not explicitly required
to reject. The audit now checks every original result against its structural
language, with conditionals omitted, and reports observed booleans. A deliberate
extra-field false positive proves the strengthened gate detects the mistake.

## Evidence and limits

- Slow replay binary SHA-256:
  `3e20b46f723c2e82cc327e775b6545ea375b1655a05ed30c4c983bc5aad8e6bf`.
- Original 67-case matrix SHA-256:
  `b5c7182274bcf6cc41540fef7f708595a00db2a6f31954e5d8f5a4f838315acc`.
- Fast-forward binary SHA-256:
  `802a06f70dd32355e65058bb2b001639dd078c0639b423cba293b60b18ff565a`.
- Expanded 70-case matrix SHA-256:
  `0341fc50af8b3f1b68f4041f76cb1b75aefb29f0a70da2acb41f16008cc906f3`.
- T7-relative evidence: `build/stage-a-grammar-replay-v3/evidence/` and
  `build/stage-a-grammar-fastforward-v1/evidence-v2/`.
- Repository records: `stage-a-grammar-replay-v3-evidence.json` and
  `stage-a-grammar-compiled-v1.json`.

These are grammar checks, not model accuracy or Stage A passage. The compiler
has not been integrated into a newly accepted semantic candidate. The next
bounded investigation inspects pinned vision keys, shapes and token/deepstack
alignment against retained receipts, without another model call.

# Repaired static review: pixel coverage verified; next experiment disputed

Owner-approved Grok request456 completed in257.6seconds with end_turn and no
observed tool calls. Its request hash matches the approved isolated snapshot.
Original Stage A remains unpassed; no new model inference was executed.

## Accepted findings and completed check

Grok agreed that repaired8B static is a valid semantic rejection and that the
adapter does not force abstention. The canonical abstention fields are grammar
constants after the status choice, not ten independent visual judgments.
The skipped repeat does not count as repeatability evidence.

Grok's proposed next check was whether static image hash e001ed01… was already
inside the seven-row pixel-parity experiment through the same CIImage entry.
It explicitly said not to recompute if existing evidence answers this.

The exact hash occurs in rows1–3 of the retained comparator. All three actual
tensors have the same verified digest and p99 error0.00620568, below0.03.
All six static input files match that source hash. Both programs use
StageAResolvedMedia.resolve and CIImage(cgImage:). Frozen generation and pixel
source hashes pass. Thus this bounded membership check is closed without
another comparator or model call. This does not claim six runtime neural tensors
were saved or establish visual conditioning. Evidence is in
`stage-a-static-pixel-membership-2026-12-05.json`.

Two source/context observations require qualification. StageAAdapterRequest.parse
already rejects data over65536bytes, so the review's stdin overlength concern is
not an established defect. Both compared8B runs retain the same row-role input
semantics; the grammar and pixel corrections still changed together, preventing
single-factor causal attribution. Other incidental review suggestions were not
accepted as causes or added to the task.

## Substantive disagreement

Grok rejects an existing4B rerun because it cannot test forced8B abstention,
the compiler does not tighten observed nuisance enums, and a4B result cannot
clear the rejected8B candidate. Those limitations are valid.

The main agent proposes a different question: does the already-installed4B,
which passed static before repair but failed scene, pass the fixed prerequisite
controls after the confirmed pixel correction? A single predeclared corrected4B
schedule would test this distinct configuration. It would not explain8B, prove
causality, guarantee improvement, or establish original Stage A passage. No
new model acquisition, open sweep, altered labels or forced observed branch is
proposed. This is a hypothesis for adjudication, not an accepted experiment.

Per the owner's division of roles, a reasoned Claude adjudication snapshot is
prepared locally. It includes both positions, full Grok review, repaired8B
numeric result, verified pixel membership and retained4B audit. It awaits
code414 for one600second text-only first-party subscription request with tools
disabled, USD2 notional ceiling and no paid API billing. No Claude request has
been sent. The owner will not be asked to decide the technical disagreement;
the pending requirement is authorization for this new disclosure.

## Must still work after this change

No runtime, model, prompt, schema, binder, label or resource limit changed.
Retained4B and repaired8B schedule audits still pass while returning candidate
reject. Failed outputs remain immutable. No completed review was resent and
no inference was repeated. Handoff and diff checks must pass at checkpoint.

After authorization, verify the adjudication manifest, account and no-tool
settings, run once, and evaluate the reasoning. Any eventual4B experiment must
first freeze fresh evidence and preserve every prerequisite and resource stop.

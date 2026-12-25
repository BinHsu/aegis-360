# Fresh repaired Qwen trial after owner-reported idle GPU

The owner reported that nobody was using the GPU and requested continued Stage A
work. This is a fresh execution condition for the existing repaired 8B candidate,
not a changed model, threshold or label. The November 29 swap-stop remains invalid
and retained; none of its skipped cases is counted as executed.

The preflight reports nominal thermal and 2629.81 MiB host swap used. Memory
compression is still substantial; idle GPU alone does not establish sufficient
unified-memory headroom. The existing monitor determines whether execution can
continue within the unchanged 5 GiB host swap-rise, 8 GiB sampled RSS, 120-second
native wall and thermal limits.

## Must still work after this change

- Runtime, model, prompt/schema, controls, labels, call order, pixel audit and
  resource limits compare equal between the v1 and v2 freezes.
- All v1 source hashes remain verified. New wrappers select only the v2 freeze
  and fresh output directory; the underlying restricted runner is unchanged.
- Five fresh isolation probes precede static first, scene first and both repeats.
  Any failure stops later calls; no occupied evidence directory is overwritten.
- Role and image receipts, strict semantic validation, byte repeatability and
  nonzero neural RSS observation remain required.
- Nineteen focused grammar, pixel-audit and image/role tests pass with zero skips.
  Original acceptance and cross-machine behavior are not proved by these tests.

## Frozen evidence

`stage-a-qwen-repaired-controls-freeze-v2.json` records parent freeze identity,
the owner's changed-host-context report, measured memory/thermal preflight and
the two wrapper hashes. The full earlier protocol remains in
`stage-a-qwen-repaired-controls-2026-11-29.md`.

External outputs relative to AEGIS_DATA_DIR:
`build/stage-a-qwen-repaired-controls-v2/runs/`.
The same adapter runtime remains at `build/stage-a-qwen-repaired-adapter-v1/runtime/`.

## Result: valid canonical abstention, wrong static label

All five fresh isolation probes passed. Static first completed normally in
102.898 controller seconds: exit zero, one invocation, group cleanup and
postcheck passed, no monitor stop, nominal thermal. MLX peak active bytes were
6,969,951,896; sampled RSS was 521,732,096 bytes. Host swap increased by
5,271,327,866 bytes (4.909 GiB), below but close to the unchanged 5 GiB stop.
This is one invocation, not sustained performance evidence.

The strict validator accepts the canonical abstention: status abstain, all
conditional fields unclear, transition_support insufficient. This demonstrates
that the compiled grammar was exercised in actual generation. It does not pass
the static label, which is no_semantic_change with fixed expected fields.
Candidate disposition is reject. Scene and both repeats were skipped, three
of four scheduled calls. No original Stage A invocation was made.

The retained decoder trace keeps observed and abstain alternatives legal.
At the first status-value token, ab has raw/masked score52 while obs has43.75,
an8.25 gap. Before both repairs, the corresponding scores were51.75 and44.5,
a7.25 gap. Neither trace records active bias. The changed gap cannot establish
absence of visual conditioning, and two simultaneous repairs prevent assigning
this change to either one individually. The format defect is repaired; the
static semantic rejection remains.

`stage-a-qwen-repaired-control-result-v2.json` preserves results, raw observation,
trace hashes and the exact choice records. Independent audit returns audit pass,
candidate reject, one completed, three uncompleted. No model process is active.
The next decision is a bounded diagnostic recommendation from Grok using a new
text-only snapshot; do not alter labels, force observed, or start a model sweep.

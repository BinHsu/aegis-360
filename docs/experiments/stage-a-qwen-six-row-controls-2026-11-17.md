# Qwen six-row original-contract controls — 2026-11-17

## Decision and frozen candidate

Owner code 830 authorized one Claude adjudication of the main-agent/Grok
semantic disagreement. It completed in 39.2 seconds on claude-opus-5-5, with
no tools, one turn, no error and $0.1385298 reported notional cost. Claude's
reasoned decision preserves the original eleven-field observation contract
and `derive_event_class`; chapter-only semantics cannot replace Stage A.
The main agent accepts that reasoning after inspecting the cited code.

Claude also requires proof that all six rows reach the processor, verbatim
original prompt/schema, restricted execution for controls, and rejection on
failed controls before touching original packets. Its table's artifact priority
is subject to the binder's first check: status must be observed. Its palette
row also has an artifact-present exception. The actual binder, not shorthand
review tables, remains authoritative.

The outbound prompt erroneously described the installed Qwen as 2B. The pinned
acquisition record and installed manifest identify **Qwen3-VL-4B-Instruct MLX
4-bit**, not 2B. No recommendation depending on the erroneous size is treated
as resource evidence. The exact original request/result remain local under
`.task-ledger/stage-a-contract-adjudication-v1/`; code 830 is consumed.

The new candidate changes only the Qwen pair adapter's input representation
and adds a processor receipt. It passes all six chronological 960x540 images
instead of only rows 3/4. The original observation prompt, schema, value sets,
and binder are unchanged. No direct story/chapter output is added. Guided
argmax decoding and the 512-token generation cap remain unchanged; no
stochastic sampling is used. Model and pinned local dependencies are reused.

Frozen hashes, runtime manifest, controls manifest, and stops are in
`stage-a-qwen-six-row-freeze-v1.json`. The compiled binary SHA-256 is
`2dd35131dda22528708bdfedd2da31c83067a869bca69b91a61bca8a5e8f7f92`.
The offline build completed in 117.27 seconds. Build/cache/runtime products
are on T7; no packages or models were acquired. Existing pinned dependency
scan/SBOM evidence is retained in the prior guided-feasibility tree. No
third-party source was modified for this candidate.

## Predeclared controls

These drawings are independent of the six original known-label packets and
contain no text, source identity, timestamp or answer. The main agent inspected
the outdoor house/tree, indoor sofa/bookshelf, missing black stripe and
palette-only grayscale images before inference. They are synthetic diagnostics,
not natural-image accuracy evidence. The rotation control permutes anonymous
panels with similar content; it is a limited permutation check, not broad
natural camera-motion coverage.

| Order | Six-row construction | Expected original binder class |
| --- | --- | --- |
| 1 | Six identical outdoor rows | no_semantic_change |
| 2 | Same outdoor setting, cyclic tile permutation in late rows | no_semantic_change |
| 3 | Outdoor house/tree to indoor sofa/bookshelf, same color palette | story_change |
| 4 | Late rows contain an injected missing vertical stripe | capture_artifact |
| 5 | Late rows are grayscale with unchanged geometry | abstain |

Each control runs twice in fresh native process groups, first/repeat before
the next control. Any incorrect class, malformed observation, receipt mismatch,
repeat-byte mismatch, resource stop or native isolation failure stops this
candidate. Do not tune this candidate on these controls. The ten-call schedule
is conditional, and skipped calls must be counted. Only a full control pass
permits preparing the original one-packet smoke and two six-packet runs.

The receipt must contain six ordered image hashes, six positive image grids,
positive per-image visual-token counts, exact agreement between grid-derived
and actual image-token counts, total input tokens, and pixel tensor shape.
This proves the processor representation, not that the model attended to or
understood every image. An all-six receipt is necessary, not sufficient.

## Restricted execution and recovery

Use the real `open_seatbelt_backend_binding`, retained asset proofs,
`_open_batch_policy_candidate`, launch ledger and `_run_native_process`, with
no mocks. Model and prompt manifests are precommitted; selected media is
rederived from original synthetic payload bytes and the sanitized bundle.
Runtime/model/prompt files are retained and checked before/after execution.
Only the original exact known sandbox-extension warning may be accepted;
other stderr is rejected. Required measurements are wall time, sampled RSS,
MLX peak/final memory, host swap and thermal state. Keep the 120-second,
8-GiB sampled RSS, 5-GiB host swap-rise and serious/critical thermal stops.

The first no-model environment probe failed before invocation because newly
created scratch directories had mode 0755 instead of required 0700. Its record
is preserved at `build/stage-a-qwen-six-row-controls-v1/runs/static/probe/`.
The corrected controller uses a distinct `runs-v2/` tree and mode 0700.
The next environment probe passed with one invocation, completed process-group
cleanup and postcheck. No semantic output had been generated at this recovery.
Additional bounded no-model checks verify repository-read denial, model-read
allowance, network denial (permission error, not connection refusal), and
scratch-write allowance before inference. These do not claim a full rerun of
all historical platform security cases.

## Must still work after this change

- Original semantic binder: eight existing tests pass without modification.
- Existing narrow diagnostic binder: two existing tests pass unchanged.
- Existing auto-directed planning: two tests pass unchanged.
- New receipt checks: three tests pass, including rejection of a consistent
  two-image receipt, reordered hashes, malformed grids and token mismatches.
- All 15 tests executed, zero skips. The controlled center-pair receipt is an
  explicit regression discriminator for the old representation omission.
- Original pair adapter, model assets, old prompts/results and original six
  packets remain unchanged; no renderer or planner integration occurs.
- Other machines, real-media semantic accuracy, sustained performance, Stage A
  acceptance and Stage B remain unverified.

## Result: resource stop before semantic output

Five no-model probes passed with group cleanup and postchecks: exact environment,
repository read denial, model read allowance, IPv4 network denial and scratch
write allowance. The initial 0755 scratch error had zero native invocations.

The first static inference then stopped on the unchanged 5-GiB host swap-rise
limit. Baseline was 2,739,866,173 bytes and sampled peak was 8,338,150,523 bytes
(delta 5,598,284,350). Sampled process RSS peaked at 819,331,072 bytes, thermal
nominal. End-to-end controller time was 65.148 seconds, including proof/hash
work; it is not model-only throughput. The owned process received SIGTERM,
returned -15, its group was gone and postcheck passed. Stdout was empty, and
final MLX metrics were absent. This is an invalid/incomplete control execution,
not semantic rejection or acceptance. The candidate is stopped: 1/10 control
invocations attempted, nine skipped; zero original Stage A invocations.

The retained processor receipt has six matching ordered image hashes, six
[1,34,60] grids, 510 visual tokens per image, 3,060 visual tokens total, and
3,461 total input tokens. It proves the six-row representation was prepared;
it does not prove semantic processing completed. Raw evidence is under T7
`build/stage-a-qwen-six-row-controls-v1/runs-v2/static/first/`.

Read-only source inspection finds the pinned runtime already uses independent
per-image vision attention and 512-token language prefill; neither a dense
joint-image attention mask nor unchunked language prefill is established as
the cause. MLX's free cache defaults to its memory limit. The next bounded
candidate can lower only the process-local free cache and add in-flight MLX
active/cache measurements, retaining resolution, prompt, schema, binder and
all safety stops. That is a hypothesis, not a causal diagnosis of host swap.
New synthetic control images must be frozen before that candidate runs. The
failed candidate and its outputs must not be overwritten or rerun.

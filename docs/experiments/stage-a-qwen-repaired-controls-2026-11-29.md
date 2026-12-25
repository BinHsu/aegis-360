# Repaired Qwen prerequisite controls

The new isolated 8B adapter combines the verified closed observation grammar
with the Qwen image-only bicubic coefficient correction. Original Stage A is
not passed by this build or its exposed prerequisite controls.

## Frozen hypothesis and execution

The retained 8B static failure emitted a noncanonical abstention. The grammar
compiler accepts the exact original schema hash and preserves both observed and
canonical abstain branches. The existing deterministic generation loop now
receives that compiled grammar. The model, prompt, original schema file, six
row roles, output binder and expected labels are unchanged.

The image processor uses the isolated package that passed all seven unchanged
numeric thresholds. This correction addresses numerical preprocessing parity;
it is not assumed to improve semantic accuracy.

`stage-a-qwen-repaired-controls-freeze-v1.json` freezes runtime, source, load,
pixel-audit and blind-control lineage. The schedule is five no-inference
isolation probes, static first, scene first, static repeat, scene repeat. A
failed prerequisite rejects this candidate and prevents later calls. Neither
these exposed controls nor build success substitutes for original acceptance.

## Must still work after this change

- Original prompt, schema, binder, six image rows and role receipts remain
  unchanged. Validate their hashes and runtime receipts before scoring.
- Both grammar status branches remain expressible; no forced observed state
  or logit bias. Existing finite-language and token replay checks pass.
- Native isolation probes must establish exact environment, repository read
  denial, allowed model read, denied network and allowed scratch write.
- Runtime capture must record one invocation, completed process group cleanup,
  and successful postcheck. Neural results require a nonzero RSS observation.
- Keep 120-second native wall, 8 GiB sampled RSS, 5 GiB host swap-rise and
  serious/critical thermal stops. Record MLX memory separately from host RSS.
- Repeats must be byte-identical and all original expected fields must match.
- Historical runtimes, shared source and failed results remain available;
  no other machines or video callers are claimed tested.

## Independent review and evidence limits

Owner-approved Grok review 294 completed in 150.1 seconds, with end_turn and
no observed tool calls. The request hash matches its approved snapshot. No
Claude call was made. The reviewer supported a Qwen-only override followed by
the full seven-row check, and identified missing native-tensor hash checks in
the standalone experiment plus an overly broad sufficiency field name.

The standalone boolean means only frame A MAE/p99 pass with the default/gray
controls. It is not full parity or semantic sufficiency. Gray-versus-reference
error and maximum scene error remain recorded; the frozen gate has no scene
maximum-error threshold. No new threshold was added after seeing the numbers.

The full Qwen seven-row check already uses per-tensor hashes and includes gray's
formula-error gate. Supplemental retained-evidence comparison verifies all 14
native tensor hashes and byte identity of the standalone default and corrected
arms with their corresponding actual processor tensors for frame A and gray.
See `stage-a-pixel-retained-lineage-v1.json`. This is a post-run lineage check,
not a claim that the earlier standalone freeze pinned those native hashes.

The model-free suite passes nine grammar/pixel-audit tests and ten row/role
receipt tests, zero skips. The initial direct receipt-test invocation lacked
PYTHONPATH and ran no tests; rerunning with the repository source path passed.
The new adapter built offline using existing pinned dependencies.

## Result: host swap stop, no semantic output

All five no-inference isolation probes passed. Static first stopped at the
fixed host swap-rise gate after 46.139 controller seconds. Host swap rose from
4,767,224,955 to 10,359,144,448 bytes: 5,591,919,493 bytes (5.208 GiB), above
5 GiB. The monitor terminated its owned process; return code -15, empty stdout,
process group gone and postcheck passed. Thermal remained nominal.

Memory telemetry reached after_load and after_prepare, with maximum recorded
MLX active allocation 5,811,344,028 bytes. Sampled RSS was 680,607,744 bytes;
it is not unified-memory usage. No after_generate record or semantic output
exists. The retained static result is invalid, not an incorrect class.

Scene first and both repeats were skipped (three of four scheduled calls),
as required. The independent schedule audit passes with candidate reject,
one attempted/stopped, three uncompleted. No original Stage A packet was run.
See `stage-a-qwen-repaired-control-result-v1.json` for measured result and samples.

A read-only host process snapshot showed other active desktop workloads;
it does not establish how much of the host swap increase each caused. None
was stopped. Do not restart the same candidate merely to reset its swap baseline.
Further inference requires a deliberately established memory-headroom condition
or a separately justified memory-reduction experiment. This checkpoint does
not authorize closing other applications or weakening the resource limit.

External evidence is under AEGIS_DATA_DIR
`build/stage-a-qwen-repaired-controls-v1/runs/`; build/runtime is
`build/stage-a-qwen-repaired-adapter-v1/`. No review or model process remains active.

# Qwen image pixel parity passes with explicit bicubic coefficients

The isolated Qwen image processor passes the unchanged seven-row pixel gate.
Original Stage A remains unpassed. No model inference was run in this experiment.

## Evidence

The previously approved Grok review completed in 252.9 seconds. It proposed
isolating bicubic coefficients, while acknowledging that its snapshot omitted
the Qwen preprocessing caller. Inspection of that caller confirmed an sRGB
tone-curve conversion before resampling. Both experimental arms preserved it.
This is a source-informed refinement, not a substantive disagreement requiring
Claude adjudication.

The standalone default arm reproduced every float in retained frame A and gray
tensors exactly. Runtime filter properties reported B=0, C=0.75. Changing only
C to 0.5 reduced frame A p99 error from 0.03380876 to 0.00620568. Gray's maximum
between-arm difference was 0.000005126, below the frozen 0.0001 control bound.
Thus coefficients explain the failing numerical tail on this frozen frame.
They do not establish the cause of any semantic failure.

An isolated copy of the existing pinned MLX language-model package then received
a Qwen3VLProcessor image-only helper with explicit B=0, C=0.5. The shared
MediaProcessing helper, video preprocessing, and all historical source/runtime
directories were preserved. No package acquisition occurred.

| Original rows | New MAE | New p99 | Unchanged criterion |
| --- | ---: | ---: | --- |
| 1–3, frame A | 0.00218104 | 0.00620568 | MAE <=0.005; p99 <=0.03: pass |
| 4–6, frame B | 0.00227441 | 0.00620580 | MAE <=0.005; p99 <=0.03: pass |
| 7, gray | 0.00169506 | 0.00169522 | Max formula error 0.00169545 <=0.01: pass |

There are only two unique scene images. Repetition does not add independent
coverage. All 3,133,440 float values per row were compared with the original
Pillow references. The original rejected v1 evidence remains unchanged.

## Must still work after this change

- Original prompt, schema, binder and labels: unchanged; no neural call made.
- Original pixel reference hashes and thresholds: reused and verified by the
  v2 preparation script; all seven rows pass.
- Default pipeline reproduction: exact equality on frame A and gray.
- Shared processor callers: no shared source edits. Only the isolated Qwen
  image caller changes; other machines and video behavior were not executed.
- Receipt rejection: four tests each on v1 and v2 reject empty/duplicate rows,
  failed execution, timeout, monitor stop and changed freeze; zero skips.
- Grammar: retained 134 slow and 280 fast-forward checks re-audit successfully;
  five finite-language/oracle tests pass, zero skips. No KV-cache claim.

## Resources and limits

The coefficient probe took 0.456 seconds and full processor comparison 2.027
seconds. These are diagnostic elapsed times, not performance benchmarks.
Both runs exited zero with no monitor stop. The two-second monitor collected
no valid RSS sample, so peak RSS and in-run resource coverage are unverified.
Baseline thermal was nominal; stored swap values are not proof of continuous
observation. Do not count these as a Stage A resource-gate pass.
Network and safetensors reads were denied by the execution policy. The new
binary performed preprocessing only; the numerical result does not establish
model visual conditioning, semantic accuracy, or end-to-end isolation.

The first standalone compile failed because the external SDK was not supplied;
the build succeeded with the matching explicit SDK. The full package build
completed offline. No failed model runs or prior artifacts were overwritten.

## Provenance and next action

Machine-readable results are `stage-a-bicubic-isolation-v1.json` and
`stage-a-pixel-parity-v2.json`. External paths relative to AEGIS_DATA_DIR:

- `build/stage-a-bicubic-probe-v1/`: two-arm freeze, binary, tensors and audit.
- `build/stage-a-qwen-pillow-packages-v1/`: isolated package and patch receipt.
- `build/stage-a-pixel-parity-adapter-v2/`: build and read-only runtime.
- `build/stage-a-pixel-parity-v2/`: unchanged references, actual tensors and audit.

Processor binary SHA-256:
`3a1dc130b678cad646e82ef2ac99c2dde338936bff02dce205f7017a9a1146f3`.
Seven-row manifest SHA-256:
`691e4eea529b1bc5ca250f3e97169f374e791483bce2c0e52bdc08e0dfd16edb`.

A text-only Grok follow-up snapshot is prepared locally and awaits owner code
294 under the current outbound-disclosure rule. It contains the standalone
probe source, runner and numeric results, not the later full seven-row result.
Do not silently add that result to the approved payload. No new review is running.
After review, integrate the previously verified grammar compiler into a fresh
isolated generation adapter; freeze prerequisite controls before inference.
Original six-label acceptance must still pass twice identically with smoke,
lineage, isolation and measured resource evidence. No remote publication is authorized.

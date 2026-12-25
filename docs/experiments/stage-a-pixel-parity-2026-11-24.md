# Stage A pixel preprocessing parity — rejected

The existing native Qwen processor fails the predeclared bounded numerical
comparison against Pillow 12.2.0 on three of six frozen synthetic image rows.
This is not evidence that preprocessing caused the semantic failures.

## Scope and method

The six rows are the unchanged occlusion scene packet: two unique images,
each repeated three times. One uniform RGB128 image is a numerical calibration,
not another semantic control. The native probe uses the production request/media
resolver and Qwen processor, without loading model weights. Both configs have
the same preprocessing parameters. Pillow converts RGB, resizes bicubic to
960x544, normalizes with mean/std0.5, and independently enumerates patch order.
Each image produces2040x1536float32 values, grid1x34x60.

Before native execution, the manifest fixed frame MAE<=0.005 and p99<=0.03,
and gray max absolute error<=0.01 against128/255*2-1. These are bounded
experimental criteria, not a claim of universally required neural tolerance.
They were not changed after inspecting the results.

## Results

| Rows | MAE | p99 absolute error | Result |
| --- | ---: | ---: | --- |
| 1–3 | 0.00398834 | 0.03380876 | Reject |
| 4–6 | 0.00328145 | 0.02903183 | Pass |
| Gray | 0.00169504 | 0.00169522 | Pass; max formula error0.00169557 |

Only two unique scene images were compared; repeated rows are not independent
coverage. All3,133,440values per row were checked. The full metrics are in
`stage-a-pixel-parity-v1.json`. A hypothetical linear-light interpretation of
RGB128 gives approximately-0.56828 and fails the gray criterion. The native
gray mean is0.00561661. This excludes that gross error for this calibration;
it does not establish complete color-management correctness.

Execution completed in2.88s with173,948,928bytes sampled peakRSS, no rise from
4,922,540,032bytes host swap, nominal thermal, and no monitor stop. RSS is not
unified memory. Sandbox policy denied network and safetensors reads. A tiny
synthetic safetensors-named read was denied and a harmless text read succeeded.
The policy checks do not establish a neural model execution boundary.

## Provenance

Paths below are relative to approved AEGIS_DATA_DIR:

- `build/stage-a-pixel-parity-v1/`: immutable inputs/reference manifest,
  raw native tensors, result/status, policy canaries and failed audit.
- `build/stage-a-pixel-parity-adapter-v1/`: build sources and runtime.
- Manifest SHA256: `d5059d8fc928cf820e62283c68845e2d7c8556b80bb19dcf466ce4c41af24b87`.
- Binary SHA256: `7ff17edc9e2dbbb41d03d48fe1320d1f8a28c1bd31841b3314d15c80b7a8892f`.

The build reuses existing owned Swift scratch and pinned dependencies; no new
dependency acquisition. Sources/reference generation and execution helpers are
versioned. Do not rerun preparation/build/execution into their occupied paths.
The auditor intentionally exits1 for this retained rejection.

## Must still work after this change

No production processor, model, prompt, schema, binder or acceptance label was
changed. The probe resolves the existing six-row packet through the same media
resolver, validates hashes, and retains source dimensions. The required
resource stops remain120s,8GiB sampledRSS,5GiB host swap rise and serious/critical
thermal. No other machine or neural generation claim follows from this probe.

## Next decision

Distinguish color conversion, resampling kernel and uint8-versus-float rounding
before changing production code. No threshold relaxation or semantic rerun is
justified yet. A frozen text-only Grok4.7High review was prepared, but automatic
approval rejected disclosure because it did not accept intent369 as covering
the concrete payload. The owner subsequently approved the unchanged snapshot with742;
the bounded review is running. Claude has no role unless a substantive unresolved disagreement arises.

Original Stage A remains unpassed; grammar integration, prerequisite controls
and all original acceptance calls remain outstanding.

The receipt auditor now rejects empty or duplicated row sets, nonzero native
exit, monitor stop, wall timeout and changed manifest identity. Four focused
tests pass with zero skips. The previous equal-length check would accept two
empty lists; the new seven-row contract rejects that controlled mutation.
Re-auditing retained tensors produces the same numerical rejection.

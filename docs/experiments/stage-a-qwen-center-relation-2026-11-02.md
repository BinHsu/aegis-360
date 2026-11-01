# Stage A Qwen narrow center-relation development screen (2026-11-02)

## Freeze before inference

After eleven-field Qwen abstention on both synthetic inputs, ask one narrower
question: did visible activity or place change at the center? Keep the same
two-image adapter, pinned model, static/palette input pairs, guided decoder,
resource stops, network denial and write confinement. Prompt SHA-256 is
`fecdb6084e604ffd7b8713fdb8ee0e603e02cdd34ba69d2daeca13a0761c6119`;
schema SHA-256 is
`280ce986fca870f13902789e26698c1b5f686d68cfce0ea1388b0608e35adb25`.
The only legal field is `center_relation` with `same`, `changed`, `unclear`.
Freeze a read-only T7 prompt tree and rehash it before each invocation.

Run static and palette-step once each in fresh output directories. Both
expect `same`: one has identical images, the other changes only color.
`unclear` is a semantic failure on these readable controls. Operational
validity requires exit zero, strict one-field JSON, choice trace and numeric
metrics. A failure rejects this narrow treatment before any real cases.
Passing both only permits a separately frozen synthetic activity/place
positive and nuisance checks. It does not authorize real-media inference or
Stage B. The controls are development data, not an independent accuracy set.

## Result

Static returned `same` in 14.165 s, palette-step returned `same` in 14.172 s,
and the separately frozen scene-step returned `changed` in 14.165 s. All
three one-shot runs exited zero with strict one-field JSON, choice traces,
numeric metrics, nominal thermal state and no resource stop. No invocation
was unexecuted. The prompt manifest SHA-256 was
`e88410fabb95af413a45b5156094943fa435bda8b4e912258b5111a69d747db0`.
Output byte hashes were respectively
`7131cdc04e601fbbc3a9cd8a889194aa517b986b57ed589bafda9af6a4d1b3ea`,
the same hash for palette, and
`a48a81553b254bb23a93ffc7860cf1018f75807e2457655ab56dabd4f3b445b6`.
Sampled peak RSS values were 903,774,208 B, 490,160,128 B and
1,011,810,304 B; host swap rises were 1,040,051,078 B, 0 B and 0 B.
The T7 result root is `build/stage-a-qwen-center-relation-results-v1/`.

The positive pair was visually inspected before inference: the before image
shows a repeated simple drawn room/couch/window; the after image shows a
repeated simple drawn mountain/sky/trail. Its SHA-256 values are
`085b24ad2709d954f8bf7077d7061db007995e2f981e19dd10cbd4de69e54e62`
and `363ec3ecae1c3663c5613ee78a1e80045acd52895b9891cbb24cd404dffaa9c4`.
This extreme cartoon contrast tests the mechanics and a coarse distinction;
it cannot calibrate a natural-video event boundary. The narrow relation
question may advance to an independent artifact question and nuisance checks,
then a frozen binder and provisional real-media pilot. It is not yet Stage A.

Later audit: these one-field choice-trace sidecars contain zero `choices`
entries. The recorded structural sidecar check passed, but no token rankings
were measured. The JSON classifications above are unchanged.

## Preregistered positive extension

After both existing negative controls, create a separate 960×540 synthetic
four-quadrant pair: a drawn indoor room with couch/window/floor before and a
drawn outdoor mountain/sky/trail after. Repeat each image for three rows,
keeping the same six-row request contract and center-pair adapter. The
scene-step relation is expected `changed`. The fixture generator is
`scripts/prepare_stage_a_qwen_scene_step.py`; freeze its six PNG hashes and
visually inspect the pair before a one-shot model invocation. Use the same
prompt, model, runtime and resource limits. A `changed` output on this
artificial pair is a feasibility observation only, not a benchmark result.

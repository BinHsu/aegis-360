# Stage A Qwen center-pair semantic screen (2026-11-01)

## Frozen protocol before inference

The two-image Qwen route passed a one-field palette sensitivity screen. This
next bounded screen tests whether it can fill the existing closed eleven-field
Stage A observation for the same two synthetic inputs, without relabeling
real media. Use the existing `StageAQwenPairAdapterV2Main.swift` binary SHA-256
`c970e593487e15c0f4fcb6ca2e5354fb5b887b29f02d8d300f5cb1f3ac295434`;
its processor receives the center pair only. Keep the pinned model tree,
input images, guided decoder, network denial, T7 write confinement and
120-second/5-GiB swap/8-GiB sampled RSS/thermal stops from the earlier gate.

Prompt SHA-256 is `94e1fc08a4e82770eb18e96fa7db7f38c03967e9c3f29a56815f1408560ee8ff`.
Schema SHA-256 is `5f0f34a8fe3000f3ff92a0baae6f88f9e43255094e05d898eca677a36c14f32d`.
Freeze both in a closed read-only T7 prompt tree and rehash before each run.
Run static first and palette-step second only after an operationally valid
static run. Each arm gets one fresh output directory and one invocation.

Operational validity requires exit zero, nonempty strict eleven-field JSON,
canonical abstention, a choice trace and numeric MLX metrics. The existing
`validate_raw_observation` and `derive_event_class` functions are the only
class binder. Static passes only when observed, activity and setting `same`,
coherence observed on both sides, transition contradicts, all four nuisance
fields absent, and derived class `no_semantic_change`. Palette-step passes
only when observed, activity and setting `same`, exposure/palette `present`,
capture artifact `absent`, and derived class is not `story_change` or
`capture_artifact`. An abstention is an operationally valid semantic failure.
Any failure rejects this treatment before real-media inference; do not tune
the prompt on these outcomes. This screen cannot establish event accuracy or
artifact sensitivity. The six provisional real cases remain untouched until
this screen passes and their own scoring protocol is frozen.

## Result

The static arm ran once. It exited zero after 20.202 s, with valid metrics and
choice trace, sampled peak RSS 698,925,056 B, host swap rise 1,624,695,112 B
and nominal thermal state. Its raw JSON SHA-256 is
`9d27c83950d256149cef9c7d64f0135368dfdda8009798179ed4c220e614cc84`.
It emitted `status=abstain` while setting coherence to `observed`, activity
and setting to `same`, and all nuisance fields to `absent`. This violates the
existing canonical abstention contract and was rejected by
`validate_raw_observation`; no event class can be derived. The palette arm
was not run (one unexecuted invocation). The exact raw output and choice
trace are under T7 `build/stage-a-qwen-center-semantic-results-v1/static/`.

The model recognized a no-change pattern in several fields, but that is not
a valid Stage A observation. This v1 treatment is rejected. The behavior
matches the earlier SmolVLM2 two-frame noncanonical abstention failure and
requires a schema/decoder enforcement check before another full-field gate.

# Stage A Qwen four-view rotation diagnostic (2026-11-02)

## Frozen before execution

The six-case provisional pilot rejected the narrow relation treatment after
three false story-change calls with visible viewpoint motion. Diagnose its
nuisance handling on a new synthetic control without changing the prompt,
schema, model, adapter, decoder or resource limits. Draw one 960×540 2×2
composite of four distinct outdoor landmark views. The after image contains
exactly the same four 480×270 tiles in a cyclic order, simulating a 90-degree
camera yaw across four cardinal views. Repeat before three times and after
three times in a fresh closed request bundle. Expected one-field
`center_relation` is `same`; the unordered view content set is unchanged.
Freeze source and copied PNG hashes, inspect the pair visually, and run once
under the existing offline one-shot Qwen relation runner. A `changed` result
supports the hypothesis that view order can confound this treatment; `same`
does not explain the natural-video false positives. This development control
cannot rehabilitate the already rejected six-case pilot or supply a fresh
holdout.

## Result

The generated pair was visually inspected. Before and after contain the
same four synthetic tiles (mountain, tree, house and water) in cyclic order.
PNG SHA-256 values are
`58c1b3314f043279eefc3ff989f9ea3ee3acb3557009bcc996a8c62ec4f034a3`
and `7ab98d525fd8a153d3fd90ca5d4cf58d5b2ddfc9cdf32eac25514f7500ec48a3`.
The one-shot run exited zero after 14.173 s with strict JSON, numeric metrics,
no resource stop, sampled peak RSS 1,572,290,560 B, host swap rise
91,100,282 B and nominal thermal state. It returned
`{"center_relation":"changed"}` (output SHA-256
`31478642008d3ad6508bb60f1135e9cc75cd3bce0ff3c34f3c73c4ef6117d2f6`),
which fails the frozen `same` expectation. Its trace sidecar has an empty
`choices` list and supplies no token-rank explanation. Raw output remains
under T7 `build/stage-a-qwen-rotation-control-results-v1/`.

This supports a view-order confound in the narrow prompt on an artificial
permutation. It does not identify the causal mechanism behind any specific
natural-video false positive. The already exposed six cases cannot be used
as a fresh acceptance set for a corrected prompt.

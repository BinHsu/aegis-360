# Stage A Qwen cross-view relation screen (2026-11-02)

## Frozen before inference

The first narrow relation prompt failed on a synthetic cyclic permutation of
the same four landmark views and on three provisional real no-change cases.
This separately frozen treatment instructs Qwen to match landmarks across
all four tiles regardless of tile position before judging a place/activity
change. Prompt SHA-256 is
`ac89c079c398a3032d8166b20ce77cc06977caab2757ccb1b5c9f2e2096f04df`;
the unchanged one-field schema SHA-256 is
`280ce986fca870f13902789e26698c1b5f686d68cfce0ea1388b0608e35adb25`.
Freeze a new read-only T7 prompt tree. Keep the pinned Qwen model, two-image
adapter, request representation, guided decoder, network denial, write
confinement, resource limits, strict JSON and metrics checks unchanged.

Use four previously frozen development controls in this order, once each:
static `same`, palette-only `same`, cyclic view-order rotation `same`, and
the drawn indoor-to-mountain scene change `changed`. Any operational or
semantic failure rejects this treatment before natural-video inference.
Passing all four would justify a fresh real holdout, not replay of the six
exposed pilot cases as acceptance evidence. Choice-trace sidecars are known
to have empty `choices` arrays for one-field schemas; no token-rank claim is
planned. This is a development screen, not a Stage A pass.

## Result

All four one-shot arms passed with strict one-field JSON, numeric metrics,
nominal thermal state, no resource stop and no unexecuted invocation. Static,
palette-only and cyclic view-order rotation returned `same`; the drawn
indoor-to-mountain scene change returned `changed`. Durations were 14.155,
12.120, 14.170 and 14.192 s. Sampled peak RSS values were 830,390,272 B,
653,787,136 B, 789,200,896 B and 1,349,632,000 B; host swap rises were
252,706,816 B, 211,487,294 B, 0 B and 40,034,632 B. The prompt-tree
manifest SHA-256 was
`94531e07dbc80a6c69bc1d1d819d1ff512a3a541f80a6800383da9450086ad5a`.
Raw outputs remain under T7 `build/stage-a-qwen-crossview-relation-results-v1/`.

This repairs the observed synthetic tile-order failure under a separately
frozen prompt while preserving a cartoon scene-change positive. It does not
establish natural-video robustness. The six real pilot cases influenced this
new treatment and cannot serve as its fresh acceptance set; a new blinded
source-diverse set and independent labels are required. Trace sidecars have
empty `choices` arrays, so no token-rank inference follows.

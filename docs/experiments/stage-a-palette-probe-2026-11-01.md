# Stage A one-field palette probe (2026-11-01)

## Frozen protocol, before invocation

This is a synthetic diagnostic of the installed two-frame SmolVLM2 2.2B BF16
video adapter, not a Stage A successor or real-media accuracy claim. The input
bundles are the previously frozen `static` and `palette_step` six-row bundles;
the adapter uses only their center rows as an ordinal two-frame video. No
media, weights or model request leaves T7. Network is denied.

The prompt SHA-256 is `73fcf9dcbd79187228f883fee3aa4ad7f2c776bee02ec768609723b591e43bdf`.
The one-field schema SHA-256 is `65867aaca8d6ea67621ecf3ed365e8d6cb11abdce8a6a29b0eb8383df71256c2`.
The only legal field is `palette_relation`, with values `same`, `changed`,
`unclear`. The expected static result is `same`; the expected palette-step
result is `changed`. Each arm runs once in a fresh T7 output directory. Run
palette even if static is semantically wrong, provided static is operationally
valid. Stop after an operational failure. The same 120-second wall, 5-GiB
swap-rise, 8-GiB sampled RSS and serious/critical thermal limits apply. Record
output bytes/hash, strict one-field validation, metrics, and unexecuted cases.
Any synthetic success only supports trying a separately frozen semantic
candidate; it cannot validate the eleven-field schema or six real cases.

## Result

The prompt/schema manifest SHA-256 was `8f929d4da60f792b9d7294af8884f95a1c41105031c08461ef90bd94c6af9dc4`.
The center image hashes were identical in `static` (`bdeeaa4d…b9f39`
twice) and different in `palette_step` (`bdeeaa4d…b9f39` then
`d7638069…8db75`). The installed video adapter selects exactly media rows
3 and 4 as before/after frames. Both invocations exited 0, emitted strict
one-field JSON and the same output bytes (SHA-256
`5225329385ebad707bfc782bb1bfb00f3b3c53e111715ae88c42eaee9d9fa591`):
`{"palette_relation":"same"}`. Static passed; palette-step was semantically
rejected. Both cases executed once, with no resource stop or stderr.

| Arm | Expected | Observed | Wall | Peak sampled RSS | Swap rise | Peak thermal |
| --- | --- | --- | ---: | ---: | ---: | --- |
| static | same | same | 8.123 s | 673,513,472 B | 1,416,489,862 B | nominal |
| palette_step | changed | same | 8.100 s | 2,868,756,480 B | 0 B | nominal |

The differing images prove a changed adapter input, not that both frames
were represented or attended to as intended inside the VLM. This result
shows the one-field prompt did not recover palette sensitivity through the
installed two-frame route. It rejects this route as the next semantic
treatment; it does not prove the weights ignore all images or all video.
No real-media successor or Stage B gate ran. Raw outputs, metrics and source
images remain under T7 `build/stage-a-palette-probe-results-v1/`.

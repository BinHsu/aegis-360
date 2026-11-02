# Stage A fresh-positive candidate search (2026-11-02)

## Frozen selection before scanning

All original Bellpuig and Old Ghost Road centers are within ±30 seconds of
previously exposed Stage A centers, leaving no eligible center there. Skiing
has only `[1,70)` and `(550,615]` seconds outside the exposed neighborhoods;
the edges allow a ±0.25-second center pair. Add the two already acquired,
license-manifested supplemental 360 sources Gaudeamus Igitur and Hundra
knektars. They have not been sent to this Stage A Qwen candidate. Their
prior local directing work is not fresh content to the agent, so any label
remains provisional and any assessment must disclose that limitation.

Verify all three source hashes against `benchmarks/manifest.toml` before and
after scanning. Decode each eligible range at 2 fps to 160×80 grayscale
using FFmpeg with two threads. Stream frames through bounded memory and
compute mean absolute adjacent-frame pixel difference. The score is only a
high-recall visual-change rank, not a calibrated story or artifact claim.
For each source choose the three largest scores at least two seconds apart,
breaking ties by earlier time. Keep source/time and score in a private T7
key. Render the selected center pairs and ±5-second context as anonymous
640×360 four-cardinal PNGs. Local visual review labels each selected center
`story_change`, `capture_artifact`, `no_semantic_change`, or `unassessable`,
with center support judged from before/after first. Do not run Qwen on this
set before local labels and an independent review are frozen. If no
positive class appears, record a data-coverage blocker rather than force
a label or move the center adaptively.

All media, pixels and private source/time mapping remain on T7. Derived
Gaudeamus/Hundra review images retain CC BY-SA 4.0 attribution; no media is
committed. This candidate search does not grant Stage A acceptance by itself.

## Result

All three existing source hashes matched the benchmark manifest before and
after the bounded 2-fps scan. The scan produced three ranked centers per
source, separated by at least two seconds. The private search-key SHA-256 is
`87a4ba39a3e502e9cc4c2df484d1f1d3ea2db19bf85185a529081009adc9649f`.
The nine candidate packets rendered 36 PNGs plus prompt and attribution,
17,748,917 B total. An independent file/hash/mode/shape audit passed all
38 files; every image is 640×360 and read-only. Snapshot-manifest SHA-256 is
`a21d630c6001812da8a0a58f58c26c08cbe3e5c80ffaa86973b9c50d0b1b89fb`.
All nine four-frame QA sheets were locally inspected before any model call.

| Source | Centers | Local center assessment | Positive yield |
| --- | ---: | --- | ---: |
| Skiing | 3 | Continuous downhill motion and viewpoint/nearby-skier movement | 0 |
| Hundra | 3 | Continuous procession, flags and spectators | 0 |
| Gaudeamus | 3 | Intentional two-dimensional title graphics fading over choir venue; unassessable as 360 camera-content events | 0 |

The nine source-free local assessments were frozen separately on T7 with
SHA-256 `9c7b2fa19ff84e2ca54db7b5fc71b1765e1b091664ca07e043c58b6760cf4285`:
six `no_semantic_change`, three `abstain`, zero supported story changes and
zero capture artifacts. These are local agent judgments from sampled silent
frames, not independent Grok, Claude, human or owner labels. No Qwen request
was run. The high luma-difference rank largely selected viewpoint movement
and edited title fades, so this frozen search did not supply a positive
class. Do not adaptively replace its nine centers and call the replacement
part of the same frozen set. Fresh positive coverage requires another
predeclared source/selection strategy or new eligible footage.

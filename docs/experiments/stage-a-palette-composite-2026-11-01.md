# Stage A single-composite palette diagnostic (2026-11-01)

## Frozen protocol, before invocation

The installed processor accepts one image. This local adapter places the
existing center before/after 960×540 synthetic images side by side in one
1920×540 CIImage, preserving the pixels and order before the model's own
preprocessing. It passes one image to the pinned SmolVLM2 2.2B BF16 model and
the same guided decoder. Source SHA-256:
`fbb779e9408bf7a0c2e0d6f09dbf1bb10ea4e541564d8e0483dabc9a33f781c9`.
Prompt SHA-256:
`77e3b0fca07ced2b2b05ad245f3a599c796abaa0a146ebb85b827ed30c559d01`.
The one-field schema SHA-256 is
`65867aaca8d6ea67621ecf3ed365e8d6cb11abdce8a6a29b0eb8383df71256c2`.

Run the existing static and palette-step frozen bundles once each, in order,
in fresh T7 roots. The expected one-field outputs are `same` and `changed`.
Static operational failure stops palette; static semantic failure does not.
Use the existing 120-second wall, 5-GiB swap-rise, 8-GiB sampled RSS,
serious/critical thermal and network-denial gates. The result is a synthetic
representation diagnostic, not a Stage A successor or real-media inference.
If palette still reads `same`, stop this route; do not tune on fresh labels.

## Result

The offline T7 build completed; binary SHA-256 was
`fd63a97f2d16bb1e9b3f0914df2c20cbda42458befc5c497357f6218bc66e259`.
The frozen prompt/schema manifest SHA-256 was
`6774b73f1bb239e45fd3159296bb48822956044e6654c5a1474644c79482f844`.
Both invocations exited 0 with valid one-field JSON and no stderr or resource
stop. Each emitted byte-identical `{"palette_relation":"same"}` with output
SHA-256 `5225329385ebad707bfc782bb1bfb00f3b3c53e111715ae88c42eaee9d9fa591`.
Static passed the frozen expectation; palette-step was rejected. No arm was
unexecuted or retried.

| Arm | Wall | Peak sampled RSS | Swap rise | Peak thermal | Result |
| --- | ---: | ---: | ---: | --- | --- |
| static | 14.171 s | 966,164,480 B | 955,640,709 B | nominal | pass |
| palette_step | 10.126 s | 3,426,533,376 B | 0 B | nominal | semantic reject |

The source combines different center image hashes on the palette arm, but
there was no separate runtime capture of the final image as processed by
the model. The finding rejects this exact prompt, representation and decoder
for the successor screen. It does not prove all single-image comparisons or
all weights are insensitive. No real-media inference or Stage B gate ran.
Raw outputs and numeric metrics remain under T7
`build/stage-a-palette-composite-results-v1/`.

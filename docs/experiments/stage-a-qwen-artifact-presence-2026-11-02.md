# Stage A Qwen artifact-presence screen (2026-11-02)

## Frozen before inference

The previous artifact prompt asks whether damage is introduced *after* a
center. The already exposed Skiing 327.25-second artifact is damaged both
before and after, so that prompt cannot use it as a positive. Freeze a
separate one-field question about visible damage in **either** center image.
Do not infer damage solely from the ordinary borders or overlap of the four
cardinal tiles. Keep the pinned Qwen model, two-image adapter, six-row
before/after representation, schema, closed-tree proof, guided decoder,
offline Seatbelt policy and per-invocation resource limits unchanged.

Screen the frozen synthetic controls in this order, once each: six identical
clean frames (`static`) → `absent`; palette-only change (`palette_step`) →
`absent`; clean drawn scene change (`scene_step`) → `absent`; artificial
missing-stripe damage introduced after (`artifact_step`) → `present`.
All four must pass strict one-field JSON, numeric metrics, trace existence,
and expected value. Any failure rejects this treatment before real-media
inference; no tuning on these four controls.

If the synthetic screen passes, use the separately rendered and visually
inspected Skiing 327.00/327.50-second pair, which shows severe damage in both
images. Resize to 960×540 with pinned Pillow Lanczos, repeat each side three
times, freeze source/copy hashes and run the same prompt once. Its expected
answer is `present`. This is exposed development sensitivity, not a fresh
positive holdout. Independently audit the one-shot result and do not repeat
or tune on this case. A pass would permit a fresh positive-class search;
Stage A and Stage B remain gated.

## Frozen natural-negative extension before inference

If the four-arm screen and the one exposed real artifact diagnostic pass,
invoke the same presence prompt once on each of the six already exposed
cross-view holdout center pairs. The input bundles and hashes are unchanged
from the earlier negative pilot. All six visually show no severe capture or
projection damage at their centers, including the case-04 rider-position
dispute (which concerns story interpretation, not image damage). Require
strict `absent` on all six with no operational or resource stop. Any mismatch
rejects this prompt as a natural-negative development screen; do not tune on
these six. A 6/6 pass remains exposed diagnostic evidence, not a fresh holdout.

## Result

The frozen prompt SHA-256 is
`d166d781ccdb78937484702a7d2dc5f59614b2b93017543fb901e4bc8f55511b`;
the unchanged schema SHA-256 is
`8f828cf5d8c3ae767d91fb71a3c890691b17d01ce8ebf4e8b2d65f117c0b6000`.
The read-only prompt-tree manifest SHA-256 is
`e520f3aec7d5cde64b1a060acdfc4a713bdf6c156eba947b5e90a5ebe6037635`.

All four one-shot synthetic arms passed: static, palette-only and clean drawn
scene change returned `absent`; the missing-stripe image returned `present`.
The first static result was valid, but the batch wrapper initially checked
for the wrong runner status string and stopped before the other arms. The
checker was corrected to `sensitivity_pass`; the completed static arm was
reused and never rerun.

The already exposed Skiing pair was resized to two 960×540 PNGs, then each
side was repeated three times in the closed request. The resized before and
after hashes are
`df7bb4443fe3522ff2da10c5a3399111d75c170775e3bedff7965677842fbbb4`
and `0f21ff10727914433331abff48d70d57fd5f84a047b4ff613de4918a7c017f45`.
The pair was visually reinspected after resizing. Its one-shot offline run
returned valid `{"capture_artifact":"present"}` with output SHA-256
`6bd20c795b22bef109c8176633c8dc745c5fda815a5cc9588940454634a90017`.

All six exposed natural-negative center pairs then returned strict `absent`
once each. Independent rehash and metrics/trace audit passed for all 11
executed arms, with zero skipped invocations; aggregate audit SHA-256 is
`532237fc7d79662110ce1a79cdb43fa80e6a2001c79a8c57d4e10cf2aa65bd4a`.
Across arms, maximum sampled RSS was 2,230,255,616 B, maximum per-invocation
swap rise 2,049,966,080 B, no resource stop. Every trace has zero choice
entries, so no token-ranking claim follows. The raw prompt, input and outputs
are in separate T7 `build/stage-a-qwen-artifact-presence-*v1/` trees.

The presence wording passes these development controls, one exposed real
positive and six exposed real negatives. It has no fresh real positive and
does not establish general natural-video artifact accuracy or Stage A
acceptance. A fresh candidate set needs independent labels before model
inference; the old six are already exposed.

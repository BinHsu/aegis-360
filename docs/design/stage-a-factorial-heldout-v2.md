# Stage A held-out 2x2 factorial v2: synthetic panel QA

Status: DRAFT, unfrozen, unrun. `acceptance_authority: false`. Visual QA only. No 4B or 8B inference. The v1 design,
freeze and results stay as recorded; v2 does not rescore them.

- Generator: `scripts/prepare_stage_a_factorial_heldout_v2.py`
- Tests: `tests/test_stage_a_factorial_heldout_v2.py`
- Draft set: `outputs/paired-review4/` on the test host

## Why v2

v1 snapped the checker phase (`seed % 17`) to its 30 px step, which left two
patterns. In the frozen v1 set, c17 and c29 are the same image pair, and early
images are shared by c01/c02/c06/c22, by c14/c20 and by c18/c40. The 40 cases hold
64 distinct PNGs and 39 distinct pairs, so they are not 40 independent inputs.

## What changed

1. Each tile and background draws independent x and y offsets over the full pattern
   period. Offset (0, 0) reproduces v1 phase 0 byte for byte for all eight backgrounds.

   | background | distinct in v1 (17 phases) | distinct in v2 | note |
   | --- | --- | --- | --- |
   | checker | 2 | 1800 | 60x60 period; a (30, 30) shift is an identity |
   | canal | 17 | 18 | y only |
   | quarry | 17 | 120 | 12x10 block jitter |
   | meadow | 17 | 784 | 28x28 |
   | waves | 16 | 16 | y only; the 16 px period was already covered |
   | kiln | 17 | 6084 | 78x78 |
   | diagonal | 17 | 48 | a y offset equals an x offset |
   | pebbles | 17 | 484 | 22x22 |

2. Hash the 960×540 RGB raster in row order. Reconstruct v1 from the pinned
   generator, original seed and frozen opaque assignment. No original T7 PNGs
   were available. Container hashes in the manifest serve local integrity only.
   Cross-case reuse on either side and overlap with v1 fail both before writing
   and on readback. Only F0B0 permits equal early and late images.
3. For early panels sharing sprite layout and background, require at least
   3% changed pixels and a wrapped Chebyshev phase distance of at least 2 px
   in at least one tile. Account for checker half-period symmetry. These
   engineering thresholds reject both the 1.78% quarry pair and the 1 px
   wave shift even though the latter changes 11% of pixels. They make no
   claim about perceptual independence. Retry seed + attempt up to eight times.
4. Use the same start and end positions in B0 and B1 for each movement
   trial. Pair it with a stationary control at the end position. Use signed displacements of +32, −32,
   +48, −64, −32, +32, −48, +64 px in main and +32, −32 px in stratum S.
   All four cells finish at half the signed displacement from the anchor.
   Only moving sprites start at the opposite endpoint. In B1, grow the repaint in rectangular rings around that opposite endpoint for
   both arms, skipping late ink. This covers the full vacated footprint.
   Match the entire late sprite and replacement masks, including clipped
   rings. The earlier draft centered each patch on the early sprite, which
   leaked motion through the late offset alone.
5. Budget round(target × late background area) per tile. Measure against a
   clean early plate reconstructed from the seed. Vacated pixels count in
   the denominator even in B0. Reject any surviving old pixel there in B1
   independently of the 0.02 fraction tolerance.

## Evidence and limits

See [reports](../experiments/stage-a-factorial-heldout-v2/). Two reseeds
removed 1 px phase neighbors. All 40 passed, with 70 distinct
rasters and 40 distinct pairs. Closest comparable early pair differed by 4.69%.
Reproduce in a fresh directory with Python 3.14.11 and Pillow 12.2.0.

```sh
python3.14 scripts/prepare_stage_a_factorial_heldout_v2.py --output outputs/issue2-replay
```

At afa0629 only B1 used paired endpoints. B0 still inherited v1 positions,
so comparing B0 with B1 also changed movement size. The new regression
failed at all ten trial indices on that version. It compares measured tile
displacements and rendered foreground masks across the four cells.
Both moving cells now have six 32 px, two 48 px and two 64 px trials
(mean 41.6 px overall and 44 px in main). The stationary controls share
the moving trials’ late masks. This removes an input imbalance. It does
not establish whether repainting hides movement under ADR 0012.

Two shuffled reads of 320×180 early/late panels scored 38/40 and 40/40
on the two factors. See visual.json for the ordered judgments. Both misses
in the first read were foreground judgments on repainted backgrounds.
At native size the c35 blocks move 32 px right and the c14 cart stays still.
Neither read found a visible pink trail. The independent reader flagged
brown edges in c29 and c15. Native tiles show the checker artwork extending
beyond both patches, including the stationary case. This remains a possible
distraction. The previous draft and its judgments are in Git at afa0629.

The offline report identifies ADR 0012, stage-a-visible-state-v2 and the
local prompt digest. This identifies the intended contract. It cannot attest
which bytes a caller actually used. Missing or corrupt captures stop replay
with a packet-specific capture error and retain earlier rows. The runner
does not invent an invocation or score an unreadable capture.

ADR 0012 remains open to challenge. Strong replacement may mask translation,
and the rectangular boundary itself cues B1. Natural camera-coupled movement,
activity and viewpoint need separate evidence. Artwork assignments still differ between arms.
Before freezing, draw a fresh private permutation seed because the draft
assignment is public. Review the
disagreements, obtain full independent labels and seal the runtime, mapping,
prompt, grammar and analysis. The offline v2 runner accepts a restricted
callback or captured stdout. No native model invocation is authorized here.

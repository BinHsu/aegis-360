# Stage A held-out 2x2 factorial v2: synthetic panel QA

Status: DRAFT, unfrozen, unrun. `acceptance_authority: false`. Visual QA only. No 4B or 8B inference. The v1 design,
freeze and results stay as recorded; v2 does not rescore them.

- Generator: `scripts/prepare_stage_a_factorial_heldout_v2.py`
- Tests: `tests/test_stage_a_factorial_heldout_v2.py`
- Draft set: `outputs/issue2-final/` on the test host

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
4. B1 starts with the early sprite bounding rectangle and grows rectangular
   rings, skipping late ink. This avoids tracing either silhouette. Within
   each tile the budget is round(target × late background area). Measure
   late background against a clean early plate reconstructed from the seed.
   The vacated area counts in the denominator even in B0. B1 rejects even
   one surviving old pixel there, independently of the 0.02 fraction tolerance.

## Evidence and limits

See [reports](../experiments/stage-a-factorial-heldout-v2/). Four reseeds
removed three close pairs and one v1 overlap. All 40 passed, with 70 distinct
rasters and 40 distinct pairs. Closest comparable early pair differed by 3.62%.
Reproduce in a fresh directory with Python 3.14.11 and Pillow 12.2.0.

```sh
python3.14 scripts/prepare_stage_a_factorial_heldout_v2.py --output outputs/issue2-replay
```

Two shuffled visual reads used opaque pairs. The implementer's side-by-side
336×189 read matched 33/40, with seven foreground errors and no background
errors. A separate reviewer saw only vertically aligned 304×171 pairs and
matched 40/40. Both orders and judgments are in visual.json. Presentation
and reviewer changed together, so this cannot isolate a layout effect.
All ten F1B1 pairs lacked a visible old sprite outline. In c09 the brown
pattern continues behind the translated kite. Remaining blue stripes are
outside the repaint rectangle. Brown checker diamonds also occur in still
controls. These reads cover two factors only. They do not certify full labels.

ADR 0012 remains open to challenge. Strong replacement may mask translation,
and the rectangular boundary itself cues B1. Natural camera-coupled movement,
activity and viewpoint need separate evidence. Before freezing, review the
disagreements, obtain full independent labels and seal the runtime, mapping,
prompt, grammar and analysis. The offline v2 runner accepts a restricted
callback or captured stdout. No native model invocation is authorized here.

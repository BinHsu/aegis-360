# Stage A held-out 2x2 factorial v2: duplicate-free draft set

Status: DRAFT, unfrozen, unrun. `acceptance_authority: false`. No model has seen
these images, and nothing here is evidence of perceptual accuracy. The v1 design,
freeze and results stay as recorded; v2 does not rescore them.

- Generator: `scripts/prepare_stage_a_factorial_heldout_v2.py`
- Tests: `tests/test_stage_a_factorial_heldout_v2.py`
- Draft set: `build/stage-a-factorial-heldout-v2-draft/` under the external data root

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

2. A PNG SHA-256 may appear in one case only, and never if v1 used it. Early must
   equal late in F0B0 and must differ elsewhere. The check runs before the blind
   snapshot is written and again on the bytes read back from disk.
3. A rejected case is re-seeded with `seed + attempt`, at most eight times, and
   logged. When the bound is exhausted, generation fails without a snapshot.
4. New master seed 90417263 and permutation seed 36251908.

Unchanged, imported from v1: truth mapping, pixel verifier, plan (32 main and 8
stratum cases), shifts, B1 fractions, sprites, compositing and the B1 repaint.

## Draft set measurements

40 cases, 70 distinct PNGs, 40 distinct pairs, no PNG shared with v1. All 40 pass the
verifier: displacement error 0 px, largest replaced-fraction error 5.4e-6.

One re-seed was used: m32 (waves) had reproduced a frozen v1 image. The wider phase
alone was therefore not enough. Over master seeds 0 to 1999, 667 plans repeat an early
image within the set and 1711 repeat one within the set or from v1, mostly on waves.

Exact dedupe does not remove near-duplicates. The closest early images with the same
sprites and background differ in 1.8% of pixels (m20/m24, quarry). m03/m07 (F0B0,
waves) differ only by a 1 px background offset.

## Open, not solved here

- **B1 swamping (ADR 0012 challenge).** In v1 the 4B answered foreground `absent` in
  all 16 non-abstained B1 cases. The large background replacement may swamp the
  foreground signal. v2 keeps the repaint method, so it cannot settle this; it needs
  its own later test.
- **F1B1 vacated patch.** The repaint skips pixels that were sprite in the early image.
  In F1B1 the vacated area therefore keeps the old background as a sprite-shaped patch,
  a cue no other cell has. v1 has the same property.

## Before any run

1. Decide whether near-duplicates and the F1B1 patch are acceptable, or revise.
2. Obtain fresh independent blind labels on the v2 snapshot.
3. Freeze set, mapping, prompt, grammar, decoding and analysis rule by hash.
4. Obtain a new owner intent for the run.

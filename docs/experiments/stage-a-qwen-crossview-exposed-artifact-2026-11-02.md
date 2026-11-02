# Stage A Qwen exposed Skiing artifact diagnostic (2026-11-02)

## Frozen before rendering or inference

The fresh six-case holdout has no artifact-positive center. The previously
reviewed Skiing 327.25-second event was labeled a stitch/stretch artifact
before the current Qwen prompts were developed. Use it as a development
diagnostic, never as a fresh Stage A acceptance case. Render exactly two
640×360 2×2 cardinal-view PNGs at 327.00 and 327.50 seconds using the same
FFmpeg `v360` 110-degree horizontal-FOV representation as the negative pilot.
Verify the original source hash against `benchmarks/manifest.toml` before and
after extraction; inspect the two center images before model inference.

The frozen artifact prompt asks whether the *after* image introduces visible
capture/projection damage. If the two rendered images do not show newly
introduced damage at this center, mark this particular representation/center
unsuitable and do not send it to Qwen as a known positive. If they do, resize
both to 960×540 via Pillow Lanczos, repeat before three times and after three
times in the closed request, and run the unchanged artifact question once.
`{"capture_artifact":"present"}` with strict operational checks is the
preregistered pass. Any other observation rejects positive sensitivity on
this exposed diagnostic. Do not tune or repeat on this case.

## Suitability screen

The source hash matched the public benchmark manifest before and after
extraction. The 327.00 and 327.50-second cardinal composites were rendered
once, with SHA-256 values
`6fa91e1b3cb05e65c634425a802852eaee1e722ef115805ca566923513aff6fa`
and `178e44ef35ed0103a26f06279798c2d1e41ff8811d5dc8747e41e54a421958f7`.
Both images visibly show severe seam/stretch damage: the before already has
a large torn white region over the snowy slope, and the after has a different
stretched wedge. Because damage is already present before the proposed
center, this pair does not test whether after **introduces** damage.
The preregistered suitability gate fails; Qwen was not invoked on this pair.
The rendered images remain under T7
`build/stage-a-qwen-crossview-exposed-artifact-input-v1/`. The earlier
artifact label described a damaged interval, not a newly introduced defect
at this exact two-image boundary. Find a documented artifact onset or revise
and rescreen a separate presence question before another diagnostic.

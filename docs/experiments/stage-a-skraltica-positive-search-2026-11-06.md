# Stage A Škraltica positive search (2026-11-06)

## Source and purpose

Wikimedia Commons page: https://commons.wikimedia.org/wiki/File:%C5%A0kraltica_360.webm

Original download: https://upload.wikimedia.org/wikipedia/commons/8/80/%C5%A0kraltica_360.webm

Creator Bojan Pintar; CC BY 3.0, confirmed on the Commons file page by
license review dated 2016-12-22. Attribution for any derivative:
“Škraltica 360” by Bojan Pintar, CC BY 3.0; reprojected/modified by aegis-360.
Accessed 2026-11-06. The local original has 304,140,347 bytes and SHA-256
`f77f441120c7f81af1e7d01630c606e474bc84ff5e1ef6deb5c5535371e555fb`.
FFprobe reports VP8 3840×1920 SAR 1:1, Vorbis audio and 113.765 seconds.
No authoritative projection tag was observed. This is a supplemental Stage A
source, not a replacement of the accepted three-source public benchmark set.
The media and all derived pixels remain on T7.

## Frozen search before content inspection

First render ERP and four-heading contact sheets at 5, 55 and 105 seconds
to verify monoscopic equirectangular layout manually; a 2:1 ratio alone is
insufficient. Abort the semantic scan if the projection is incompatible.

If compatible, decode the complete `[1,112]` second range at 2 fps,
scale each ERP frame to 160×80 RGB and stream frames. Convert each frame
to a normalized 8×8×8 RGB histogram and rank adjacent frames by
Jensen-Shannon divergence. This rotation-tolerant score only proposes
abrupt whole-scene changes. Select the top five pair centers separated by
at least three seconds, ties earlier. Record center times and scores in a
private T7 key. Render four 640×360 cardinal-view packets per center at
offsets -5, -0.25, +0.25 and +5 seconds (clamp eligibility to [6,107]
to allow all four). Freeze the PNG and attribution hashes before labeling.

Local review first checks each before/after pair for a supported exact-center
`story_change`, `capture_artifact`, `no_semantic_change` or `abstain`.
Context may explain but cannot invent the center event. Only a local positive
with clear before/after evidence proceeds to independent Cursor Grok 4.7
High review on a frozen read-only snapshot. The user requested no Claude
for this continuation. Qwen inference follows only after independent labels
are frozen. A missing positive is a data-coverage result, not a model failure.

The source contains audio and likely identifiable people; no derivative is
approved for publication by this local diagnostic. No normal command or test
downloads this file implicitly.

## Result

The three timestamp ERP and four-heading previews showed a consistent
monoscopic mountain panorama and plausible poles/seam; manual projection
validation passed for this diagnostic. The source hash matched before and
after the scan and rendering. FFmpeg streamed 222 160×80 RGB frames and
ranked 203 eligible adjacent pairs. The hidden key SHA-256 is
`dfe276b5e987f48a3fc0e188ac8cbd6aad5d4b333ab1739f6a237b45d7e9e9c0`.
Five centers were frozen before local labeling, and 20 640×360 RGB PNGs
were rendered. All 22 snapshot files passed independent byte/hash, PNG
mode and shape audit; the manifest SHA-256 is
`2831afb665cb64ae99700511d8708f7bf2dfdc584629096d9e5563f46de8ee4d`.
Snapshot size is 7,373,457 bytes. All five four-frame QA sheets were
visually inspected.

The private local assessment SHA-256 is
`5b812e3a373108423e023a0ab6514269334d86cc24f6e45f03cf5f370377e6f8`.
All five before/after pairs retain the same summit rocks, climber where
visible, and mountain horizon. Large changes come from camera movement
near rock faces or viewpoint rotation. Each center is provisionally
`no_semantic_change`; zero supported story positives and zero capture
artifacts. No Cursor Grok or Qwen call was run on these five, as the
frozen protocol routes only local positives to independent review.

This source adds valid ERP footage but does not fix positive-class coverage.
The local judgments are based on sampled silent frames. They do not prove
absence of events in unsampled frames or audio. A different source with
documented discrete transitions, or a separately preregistered event-aware
selection strategy, is required for Stage A acceptance.

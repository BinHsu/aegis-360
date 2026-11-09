# Stage A two-source holdout — 2026-11-09

## Frozen before acquisition and image inspection

Acquire these original Commons videos to the approved external media root:

- NASA VR-360 Astronaut Training- Space Walk: NASA/Harmonic training
  footage, Commons PD NASA with a 2017 license review; 583260482 bytes,
  SHA-1 d5b019a65fcb69b89d83b6a1a47b0d9e08582e70, 176.893 seconds.
  https://commons.wikimedia.org/wiki/File:NASA_VR-360_Astronaut_Training-_Space_Walk.webm
- Anıtkabir ( Atatürk ) 360 Derece Video Panorama Gezinti - 360 Degree
  Video: 360TR, CC BY 3.0, reviewed 2019; 291173234 bytes,
  SHA-1 518315ce6bb69420ac8fd13fa26c50bd595abda5, 131.461 seconds.
  https://commons.wikimedia.org/wiki/File:An%C4%B1tkabir_(_Atat%C3%BCrk_)_360_Derece_Video_Panorama_Gezinti_-_360_Degree_Video.webm

Verify original size/SHA-1, record SHA-256 and probe metadata. Both report
3840x2048, so inspect raw and cardinal samples at 10%, 50%, 90% duration
before treating content as ERP. Abort that source if the layout is EAC,
stereo or otherwise unusable. The NY ferry candidate was excluded at
metadata discovery because Commons explicitly categorizes it as EAC.

Render the full timeline at 1 fps, 160x80 in bounded sheets. Run the existing
FFmpeg scene detector at 10 fps, 320 pixels, threshold 0.25. Keep up to five
highest-scoring eligible centers per source, separated by >=2 seconds and
within [15, duration-15] to permit six-row context. Also use fixed controls
at 25% and 60% of duration, rounded to 0.1 seconds, unless within 2 seconds
of a selected peak. No backfill if a control overlaps. These are candidate
roles, not labels. Freeze all centers and hashes before local review.

Use the established six-row 960x540 cardinal montage at offsets -15,-5,
-0.25,+0.25,+5,+15 seconds and horizontal FOV 110. Model input retains only
anonymous row references. Local review records center assessability,
shared static landmarks, place before/after and activity before/after.
Unresolved relocation is unclear; obscured centers cannot borrow labels
from context. Artifact presence is assessed in either center image using
the already frozen presence prompt, excluding montage borders and ordinary
water droplets. Freeze local labels before Grok direct-image review.

Grok reviews eligible packets with identical criteria and no model answers.
Disagreements stay excluded unless visually resolvable before Qwen calls.
Qwen runs the frozen relation and artifact-presence prompts on each eligible
case once plus one repeat for stability; no model or prompt changes. A
bounded class diagnostic passes only if every independently supported label
matches with valid output and identical repeats. Report counts by source,
class and exclusion reason; require positive and negative evidence in each
source before claiming a two-source relation pass. Missing artifact positives
mean artifact-positive coverage remains open. Any semantic miss rejects this
bounded treatment; do not repair labels after model output. This small set
cannot establish population accuracy or overall Stage A acceptance.

## Results

Pending acquisition and execution. No images inspected or Qwen calls made
when the protocol was frozen.

## Executed result (2026-11-10)

Both originals matched the recorded size/SHA-1. SHA-256:
NASA NBL `a74c77d8ef7e120b8a3d00a850432b7237bc4589eb5e0f7d859baa64ab80e6c7`;
Anitkabir `b1f72254cd4609826ec8a87308da16614cec433e10f9a5792f3e50b26f99317a`.
Three raw/cardinal samples per source showed credible ERP; no stereo/EAC
layout was observed. Full 1-fps timelines were personally inspected.

The frozen NBL scan yielded zero peaks; controls are 44.2 and 106.1 s.
The Anitkabir scan yielded five peaks, only 29.0 and 52.6 s eligible;
controls are 32.9 and 78.9 s. The 29.0-s after center is whiteout and is
excluded for assessability. Both NBL controls and both Anitkabir controls
were locally labeled same; the 52.6-s exterior-to-interior pair was changed.
All five eligible pairs were locally artifact-absent. Five no-tools Grok
reviews independently matched both labels for all five pairs before Qwen.
Local-label SHA-256:
`eb83d85df984e247980cb2eb9dea3f14e87a66eb41d6ea13df55dcca163b9431`.
Qwen input-manifest SHA-256:
`9e937fe0d85de0e752dde908b40496d1bfc8f191dbbc7765f48665ed5d6d2f27`.

All 20 offline calls completed with valid output, required metrics/traces,
no resource stop, and byte-identical within-case repeats. Relation matched
4/5 frozen labels: Qwen returned same twice on the 52.6-s exterior/interior
pair. Artifact presence matched 5/5 absent labels twice each. These are five
cases, not twenty independent samples. No fresh artifact positive was found.
The two-source positive/negative coverage gate is unmet because NBL has no
positive. The relation treatment also fails its frozen all-labels-match gate.
Do not change that historical score after seeing Qwen output.

The actual native input images were rehashed against the reviewed centers;
rows 3/4 are correctly bound, and the native adapter selects media[2]/media[3].
Thus an input-order/copy mistake is not supported. The choice traces contain
empty choice lists, so no token-ranking or decoder-causality claim follows.

Host: configured reference M4 MacBook Air/16 GB (inventory not remeasured in
this run); macOS 27.2 build 26B123, arm64, FFmpeg 8.1.1. Frozen Qwen model,
prompt and runtime hashes are in every result. The existing offline adapter
uses two 960x540 cardinal images at ±0.25 s, linear v360 interpolation,
110-degree horizontal FOV. Elapsed per invocation 12.123–14.183 s; maximum
sampled RSS 3177807872 bytes and maximum observed host swap rise 3230924800
bytes. RSS is sampled process memory, not total unified-memory use; host swap
is not attributed exclusively to this process. This is no sustained benchmark.

A subsequent blind Claude Opus 5.5 visual adjudication received only the two
central images and the semantic question, without prior answers. It chose
same at the monument/site level, while explicitly accepting changed at the
exterior/interior sub-location level. It returned a prose-valued
center_relation plus a separate label field, so this is qualitative review,
not a canonical schema-valid label for the scored test. It identifies a real
rubric ambiguity rather than proving Qwen correct. This does not overwrite
the frozen Grok/local label or rescue the failed gate.

## Decision needed before further semantic tuning

Owner must settle the product granularity: does entering a distinct indoor
space count as a new scene even within the same destination and ongoing tour,
or should the relation gate stay at the broader visit/activity level?
Recommended: recognize the new visual scene while retaining the same story
chapter. That choice requires a new explicit scene-level rubric and prompt;
the current exterior/interior case then becomes development evidence only.
Choosing a broader chapter-level target instead requires new labels and a
fresh holdout. Neither choice licenses post-hoc relabeling of this scored set.
Stage B remains gated. No inference or external reviewer remains active.

## Recovery and evidence locations

Anitkabir packet preparation initially ran before its scene scan completed;
it failed with an empty output directory and no images. The prerequisite
check was moved ahead of output creation, and the empty directory was reused
without deletion or overwriting. The completed packet set was rendered once.

Originals/probes: external `media/stage-a-two-source-nov09/`.
Projection/timeline/packets, immutable review requests, labels, Claude
adjudication, Qwen input and all result trees:
external `build/stage-a-two-source-nov09/`.
Audit: `python3 scripts/audit_stage_a_two_source_qwen.py`.

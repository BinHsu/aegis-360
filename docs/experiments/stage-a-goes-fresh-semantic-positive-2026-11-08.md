# Stage A GOES-S fresh semantic-positive search (2026-11-08)

## Frozen protocol before acquisition or viewing

The current Qwen cross-view relation prompt classifies a **different
underlying place or activity**, not a camera-angle edit within the same
activity. The RS-25 scene-cut screen did not test that target. Search a
new public 360 source explicitly described as showing fairing work,
rocket transport and launch, which are potentially different activities.
The description is a source-selection rationale, not a label.

Source: Wikimedia Commons original “GOES-S Atlas V Launch in 360
FfLIVGxNhxY.webm”, NASA's Kennedy Space Center; Commons marks it US
public domain as a NASA work and records a 2020 YouTube license review.
Source page:
https://commons.wikimedia.org/wiki/File:GOES-S_Atlas_V_Launch_in_360_FfLIVGxNhxY.webm
Commons reports 331,126,026 bytes, SHA-1
`ad3bd83c6e70325ff6af28efe49f5e7c8b3f511b`, VP9/Opus,
3840×2048 and 184.141 seconds. A non-2:1 ratio requires explicit
manual projection validation; no metadata or ratio alone proves ERP.

Acquire the original only to T7, verify the reported size/SHA-1,
record local SHA-256 and FFprobe metadata. Render ERP and four-cardinal
samples at 10, 90 and 170 seconds; abort if usable content is not
credible ERP. Stream a full 1-fps 160×80 timeline in bounded sheets.
Run the existing FFmpeg scene detector at 10 fps and 320-pixel proxy,
threshold 0.25. Exclude the first and last 5 seconds, rank the five
highest peaks separated by at least two seconds, and render ±5 and
±0.25-second four-cardinal packets. Inspect all five center pairs
locally under the exact Qwen construct: `changed` only if underlying
place or activity differs across the center, `same` if the same
activity remains despite a camera move, and `unassessable` for
graphics, occlusion or insufficient landmarks. Freeze local labels
outside reviewer inputs before Grok.

Ask Grok 4.7 High via the previously validated no-tools ACP direct
image route, using the **same place-or-activity construct**. Only a
fresh center independently supported as `changed` enters the
unchanged local Qwen six-row relation prompt. Run it once and repeat
once with frozen settings; audit operational state, image and request
hashes, exact schema, output equality and resource metrics. Keep
Qwen isolated from the network. Do not use Claude. A failed or absent
positive is recorded rather than repaired after seeing Qwen's answer.

One fresh positive can falsify a general recall claim if missed, but
cannot establish population accuracy if detected. Stage B remains
gated pending broader acceptance evidence.

## Result

Completed; see measured result below.

## Measured result

The original matched Commons size and SHA-1. Local SHA-256:
`7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da`.
FFprobe confirmed VP9/Opus, 3840×2048 and 184.141 seconds. Manual
cardinal samples at 10, 90 and 170 seconds showed credible panoramic
content despite the non-2:1 frame. The bounded full 1-fps timeline
contained 184 frames. The fixed 10-fps scene scan yielded only three
peaks above 0.25, so the five-peak rule had three eligible entries:
6.6, 56.0 and 80.9 seconds. The first crosses title graphics and is
unassessable. The other two cross tower-to-transporter and transporter-
to-launchpad changes. Local labels were frozen before Grok.

The 12-PNG snapshot manifest SHA-256 is
`2fbc345e0e8ffee47eafbb4a46d9911da76f963b29d14a928e7e2e2261689a27`;
local assessment SHA-256 is
`c929bfff3d54ad36a983b08b3eb37e9bd5af6910fd4cfc1344b2900fb13f3ebe`.
Grok 4.7 High ACP direct-image requests for both eligible centers
completed in ask mode without tool calls and returned `changed` with
visual reasons grounded in the sampled images. The selected route is
recorded in the raw manifests; the service's underlying model identity
is not independently attested.

The unchanged local Qwen3-VL 4B cross-view relation prompt ran twice
on each six-row 960×540 packet, offline. All four invocations exited
zero with strict `{"center_relation":"changed"}`, required choice
traces and metrics, no stderr, no skipped case, and byte-identical
first/repeat output per center. Across the four runs, elapsed time was
14.146–14.195 seconds, sampled peak RSS 716,750,848–1,159,249,920
bytes, observed swap rise 0–1,134,884,291 bytes, and thermal state
nominal. The audit command `python3 scripts/audit_stage_a_goes_positive.py`
checks source, frozen labels, snapshot/request/image hashes, independent
responses, schema, traces, and repeat equality; it passed.

## Conclusion and limits

This is a **fresh real positive diagnostic** for the exact relation
construct: two sampled, independently supported editorial transitions
between underlying places/activities were detected by the local model.
It corrects the earlier absence of fresh positives. The two centers
come from one NASA edited film and are correlated; this is not a
population recall estimate or a blind human preference test. It does
not establish natural continuous-event onset, full-video understanding,
artifact-positive generalization, or final Stage A acceptance. The
RS-25 camera cut remains a same-activity example, not a semantic miss.
The next acceptance work is a source-diverse, frozen positive/negative
holdout with independent labeling and a separate artifact-positive
probe. Stage B stays gated.

T7 source: `media/stage-a-goes-fresh-semantic-v1/`.
T7 frozen search and reviewer outputs: `build/stage-a-goes-fresh-semantic-v1/`.
T7 model inputs: `build/stage-a-goes-qwen-input-v1/`.
T7 model results: `build/stage-a-qwen-goes-positive-results-v1/`.

# Stage A LCS-15 event search (2026-11-06)

## Source and hypothesis

Commons source page:
https://commons.wikimedia.org/wiki/File:360_Video_of_LCS-15_Christening_and_Launch.webm

Original URL:
https://upload.wikimedia.org/wikipedia/commons/1/1e/360_Video_of_LCS-15_Christening_and_Launch.webm

The file page attributes the 70.961-second 3840×1920 VP9/Opus video to
the U.S. Navy under CC BY 3.0, with a 2019-12-06 automated license
review. The description reports a christening followed by a sideways
launch into a river. A Commons discussion says the 2019 replacement
changed the file from EAC to equirectangular. These are source claims,
not proof of actual projection or of exact event times. Attribution for
derived review media: “360 Video of LCS-15 Christening and Launch” by
U.S. Navy, CC BY 3.0; reprojected/modified by aegis-360.

## Frozen protocol before local content inspection

Acquire the original into T7 and verify its reported 122,876,221-byte
size and Commons SHA-1 `23ffdeccd671b4e5e7d8711d51ca1110efd7ba55`,
then record local SHA-256 and FFprobe metadata. Render ERP and cardinal
views at 5, 35 and 65 seconds. Abort if manual projection validation
fails. Decode the entire source at 1 fps into bounded 160×80 contact
sheet frames with timestamps; no full-resolution frame collection.

From the contact sheet, inspect for three event types in this fixed
order: (1) bottle-to-hull contact or break, (2) first clear sustained
sideways hull movement, (3) first visible hull-to-water impact/splash.
For each actually visible event, choose the earliest center on the
half-second grid at which before/after 0.25-second images bracket that
event. Freeze a private source/time key before rendering the review
packets. If the 1-fps sheet cannot locate an event to half-second
precision, use a bounded 4-fps search only in the 4-second neighborhood
of its first visible one-second frame; keep the rule and result in the
private key. Do not invent an event absent from pixels or use source
description as a label.

Render each selected center at -5, -0.25, +0.25 and +5 seconds as a
640×360 four-cardinal-view PNG. Keep only centers with all four offsets
inside the file; report skipped edge events. Local review labels the
before/after center first. A supported real positive enters an
independent Cursor Grok 4.7 High read-only review of a frozen hashed
snapshot. The owner requested no Claude for this continuation. Freeze
both labels before any local Qwen inference. Accept no time inferred
from audio, title or context alone. This is a fresh source to Qwen,
but one eventful clip cannot establish general positive recall.

All source and derived media stay on T7. No normal test downloads the
source. No derivative publication follows from this diagnostic.

## Result

The original matched the Commons SHA-1 and byte size exactly. Its local
SHA-256 is
`ac8b11ae03608825ba85d0de268323786370223a43725a740d359eb1747e0dde`.
FFprobe reports VP9 3840×1920 SAR 1:1, Opus, duration 70.961 s.
ERP and four-heading views at 5, 35 and 65 seconds show a plausible
single panoramic shipyard scene and stable horizon, so manual projection
validation passed for local analysis.

The 1-fps whole-span contact sheets contain 71 bounded 160×80 frames.
Two four-second event neighborhoods were inspected at 4 fps. Bottle
contact/break and first water impact could not be isolated visually,
so those two event types were skipped. The frozen private event key
selects one center at 42.0 seconds for the first clear sustained
sideways hull movement. Key SHA-256:
`027fb682221a45bc7148ffe628a8e8bdbefa535f016baf74501f9209574f585b`.

The center packet has four 640×360 RGB cardinal PNGs plus prompt and
attribution, 1,321,080 bytes total. An independent file/hash/mode/shape
audit passed all six files. Snapshot manifest SHA-256:
`efd9154d4c1d6388108af63d7778b0b01b67da60a33d1368cd0005ac28672f3d`.
Local before/after review provisionally labeled the hull advancing
relative to fixed shore/crowd context as `story_change`. It cannot
prove the first instant of launch occurred exactly at center; this
uncertainty is explicit in the frozen assessment, SHA-256
`f74a8a4c8bcf9baf11b1d07b85d0e0e622256004640e416f54ef37475dc4830b`.

The exact Cursor read-only request manifest binds six files, prompt,
account `<redacted-account>`, route `grok-4.7-high`, one-request
batch and read/glob-only scope. Its canonical SHA-256 is
`47666511c5c7fccec8c9a2d3e4673364bdedc5eba5f88f61885b11466c4afae7`.
The first runner preflight was blocked by CLI logout. The owner then
completed Google login, and `cursor-agent status` confirmed
`<redacted-account>`. One frozen Grok request launched. Its event
stream showed a glob confined to the snapshot followed by a grep
confined to the snapshot. The frozen runner allowed read and glob only,
so it stopped the child on the grep request before any image read.
Run status: `invalid`, exit 143, `disallowed_tool_call`, 0/4 images
read, no result. The event stream and status are in the T7
`build/stage-a-lcs15-event-search-v1/cursor-run-v1/` directory. This
is a tooling-scope failure, not a semantic judgment. No Qwen inference
has run on this packet. A revised bounded request may allow grep inside
the same isolated snapshot; its manifest and runner must be frozen and
audited before launch. The provisional local label alone grants no
Stage A acceptance.

A v2 request kept the same six files and prompt, allowing read, glob,
and grep only within the snapshot; canonical request SHA-256:
`4cbf3232fd2d8e5e4871507b07bfc239ad1718c95dc977e4ab641efe8cd01533`.
It read all four PNGs. Grok then requested a Python shell command to
compute pixel differences. The guard stopped the child before that
command executed: `invalid`, exit 143, `disallowed_tool_call`, 4/4
images read, no success result. Its event stream and status are in
the T7 `build/stage-a-lcs15-event-search-v1/cursor-run-v2/` directory.
Neither attempt produced a valid independent semantic label. The
shell request was outside the reviewed request scope, so it was not
silently broadened. No Qwen inference has run on this center.

Subsequent direct-image ACP review used the same four PNGs without
agent file or shell tools. It passed synthetic and previously labeled
real positive/negative route controls, then returned `refuted` for a
discrete event at this center. Personal reinspection of the center
pair agrees: the wider launch movement is visible, but its onset is
not isolated at 42.0 seconds. This supersedes the provisional local
`story_change` label for this center. See
`stage-a-cursor-acp-direct-image-review-2026-11-06.md` for the frozen
requests, controls, audit and limitations. No Qwen inference ran.

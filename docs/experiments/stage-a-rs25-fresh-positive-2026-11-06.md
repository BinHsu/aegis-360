# Stage A RS-25 fresh positive search (2026-11-06)

## Frozen protocol before acquisition or viewing

Source: Wikimedia Commons original “Smoke and Fire with a 360 View of
RS-25 Engine Test.webm”, NASA's Marshall Center, public domain in the
United States as a NASA work, reviewed on Commons in 2017. Source page:
https://commons.wikimedia.org/wiki/File:Smoke_and_Fire_with_a_360_View_of_RS-25_Engine_Test.webm
Direct original:
https://upload.wikimedia.org/wikipedia/commons/d/d1/Smoke_and_Fire_with_a_360_View_of_RS-25_Engine_Test.webm
Commons reports 281,913,793 bytes, SHA-1
`6b720339d4f103c4717da1c333d584d982a4e563`, VP9/Opus,
3840×1920, duration 149.941 seconds. The description says this is a
shortened highlight with camera locations near a rocket-engine test
stand. Neither the description nor a 2:1 ratio proves ERP geometry
or exact event times.

Acquire the original only to approved T7 storage. Verify size, SHA-1,
local SHA-256 and FFprobe metadata. Manually inspect raw ERP and four
cardinal views at 5, 75 and 140 seconds; abort if projection is not
credible. Stream a full 1-fps, 160×80 contact timeline and inspect it
for title overlays and camera cuts. Separately run FFmpeg's existing
`scene` score at 10 fps on a 320-pixel-wide proxy. Rank eligible scene
peaks after excluding the first and last five seconds, keep the five
highest separated by at least two seconds, and render ±5 and ±0.25
second 640×360 four-cardinal-view packets. No model sees source names,
peak scores or provisional labels.

Local review classifies the center pair first as discrete `story_change`,
`capture_artifact`, `no_change`, or `unassessable`. A cut between two
substantive camera locations is a story change; a title fade, ordinary
continuous motion or changing light alone is insufficient. If any
center is a visually supported story positive, freeze the private
source/time key and local assessment before one independent Grok 4.7
High ACP direct-image request per candidate. Use the already audited
no-tools `ask` mode route. Do not use Claude. If Grok supports a fresh
positive, run the unchanged local Qwen center-relation prompt once,
then repeat once for operational repeatability, with frozen settings.
If no candidate passes, record the five failures and seek another
source; do not force a label.

This source is fresh to the current Qwen prompt, but editor cuts in a
NASA highlight test scene-boundary sensitivity, not natural action
onset accuracy. The result may support or reject that narrower class;
it cannot alone establish general Stage A acceptance.

## Results and construct correction

The original matched Commons byte count and SHA-1 exactly; local
SHA-256 is `ec875613798a38e9f8fdca022711d418c848e6f9c7c3ebd0003940866714a6d1`.
FFprobe found VP9/Opus, 3840×1920, 149.941 seconds. The opening
five-second sample is a title, while the 75- and 140-second ERP and
cardinal samples show credible panoramic geometry. The full 150-frame
1-fps contact timeline and 10-fps/320-pixel scene scan completed.
Eight peaks passed the existing 0.25 scene floor; the frozen top five
were 89.8, 97.2, 76.3, 117.4 and 108.0 seconds. The hidden selection
key SHA-256 is
`b918eaf0c06c6e585a326427f3f85607fd6ac6d6c5b0214cf20f25a9da44872d`;
the 20-PNG snapshot manifest SHA-256 is
`7c5f137453657752d6066ee0369424b48592f096f88b167ee0d47a04f1a595fb`.

Local review provisionally marked the first two peaks as substantive
camera-location edits. Grok direct-image review refuted case 01
because the before frame was obscured by lens water, and supported
case 02 as a clear switch from an observer area with people and
tripods to a test-stand-adjacent camera. Both no-tools ACP requests
completed. The local label for case 01 is superseded by the narrower
`refuted` observation. The other three selected peaks were not sent
to Grok or Qwen.

The first Qwen bundle used 640×360 review PNGs and failed before
inference because the native adapter requires 960×540. Its exit 3
and empty output are excluded from semantic scoring. A newly frozen
six-row 960×540 bundle then passed the adapter twice with the unchanged
cross-view prompt and model. Both runs returned byte-identical
`{"center_relation":"same"}` in 14.168 and 16.202 seconds; sampled
peak RSS was 755,433,472 and 700,186,624 bytes, swap rises
3,473,795,973 and 3,438,091,960 bytes, thermal nominal. The audit
checks source and input hashes, strict output, traces, metrics, zero
skipped invocations, and exclusion of the failed-size attempt.

Reading the exact frozen Qwen prompt changes the interpretation:
`changed` means a different underlying **place or activity** after
matching landmarks across views. A camera edit within the same NASA
engine test does not satisfy that target, even if it is a useful
director shot change. The two `same` outputs therefore are not a
fresh positive-class miss. The Grok question included camera-location
cuts, so the two agents answered different constructs. This source
cannot close Qwen positive recall for the current prompt. The next
fresh source must contain a cut between places or activities, and
its independent review question must use Qwen's exact target.

## Interpretation superseded on 2026-11-09

The claim above that same activity establishes a correct `same` answer is
too strong because the frozen question also names place. A uniform review
finds RS-25 case 02 ambiguous between one test site and distinct functional
zones. Its two observed Qwen outputs remain unchanged, but the case is
neither a scored correct negative nor a scored missed positive. See
`stage-a-label-consistency-2026-11-09.md`.

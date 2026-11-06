# Stage A Cursor ACP direct-image review (2026-11-06)

## Question and frozen treatment

The first two LCS-15 Cursor CLI attempts were invalid because Grok
requested text search, then a Python shell command, beyond their frozen
tool scopes. Test whether a direct image input route can produce a
bounded visual verdict without file or shell calls. Cursor's official
Python SDK 1.3.1 supports image messages and tool allowlists, but its
local agent requires a separate API key unavailable on this machine.
Use the installed Cursor CLI's documented ACP interface instead, with
the existing `<redacted-account>` login. The ACP handshake advertises
`promptCapabilities.image=true` and a Grok 4.7 High model ID. Use `ask`
mode, no client filesystem or terminal capability, no MCP servers,
reject every permission request, and send four PNGs as labeled image
blocks in one prompt. The selected model ID is
`grok-4.7[context=256k,reasoning_effort=high,fast=true]`, the only
advertised Grok 4.7 High variant in this ACP session. No Claude call.

The prompt asks for `supported`, `refuted`, or `unassessable` for a
discrete center story change. It requires before/after ±0.25-second
evidence first, treats ±5-second images only as context, and forbids
tool calls, code, audio inference, and unsampled-frame inference.
Each request is separately hash-bound to four exact image files, prompt,
account, route and tool policy. The no-tools client stores only the
model's text response and bounded operational metadata; image base64
is never logged. All media and raw results remain on T7.

## Discriminating controls and result

The frozen synthetic static control has four nearly identical 2x2
views with a one-pixel object shift at the center; expected `refuted`.
The synthetic scene-change control changes all four views from a drawn
interior to a drawn mountain exterior between before and after; expected
`supported`. These prove the input route and coarse visual distinction,
not real-video accuracy. The existing `case-01` of the six-case
cross-view holdout is a previously independent-reviewed real negative.
The Old Ghost Road hut-interior to deck `case-03` of the prior successor
review is a previously independent-reviewed but exposed real positive.
Those two test natural footage under the same prompt and image route.

| Case | Prior status | ACP verdict | Operational result |
| --- | --- | --- | --- |
| Synthetic static | refuted | refuted | complete, no tools |
| Synthetic scene change | supported | supported | complete, no tools |
| Real motocross `case-01` | refuted | refuted | complete, no tools |
| Exposed Old Ghost Road `case-03` | supported | supported | complete, no tools |
| LCS-15 t=42.0 | local provisional supported | refuted | complete, no tools |

The audit script rehashed all five canonical request manifests and 20
image inputs, checked the per-run `end_turn` response, absence of tool
requests, strict three-field JSON, and each frozen expected status.
All five passed; zero skipped invocations. Frozen request SHA-256s in
table order are
`7bbf94895fc063afe3723f4400c9897ca67be465bda2929054c103d9b8237041`,
`eef64772840b93447beeee4f68f4205411a5672ba4924a3283397631aa6b838f`,
`6e7b13be4575bab5b21336e4ea42491734a86bf7a9c97a1cf10c4ca442478f30`,
`5870a25864bc79a6b5bb2c799c7afe0b9c437a854f2dcfdb6004ccfb513e46fc`,
and `871229cfcebd11febf27798e8b81bc40657b8f8231bee29a3355ca60fd715a48`.

For LCS-15, Grok reported the same shipyard and tug views before and
after, with only slight line motion at the center. The hull's large
position change and visible number 15 appear in the +5-second image,
outside the center decision pair. Direct personal inspection of the
four actual PNGs agrees with this narrower observation: there is
movement over ten seconds but no visually isolated action onset in
the 0.5-second bracket. The earlier local provisional `story_change`
label is superseded by `refuted` for this center. This does not prove
the full launch lacks an important event; it shows that t=42.0 is not
a supported center-positive example under the frozen protocol.

## Limits and next step

The two real controls were previously exposed; this is a route and
judgment diagnostic, not fresh positive-class acceptance. The ACP
metadata advertised Grok 4.7 High and the runner selected that route,
but the underlying backend identity was not independently attested.
Five cases cannot estimate general visual accuracy. The LCS-15 result
is a sampled-frame judgment, not a full-video or audio judgment.
No local Qwen run is justified on this center as a fresh positive.
Stage A still needs a predeclared fresh positive with a discrete center
event and independent agreement before Qwen inference. Stage B remains
gated. Raw manifests and results are under T7
`build/stage-a-cursor-acp-direct-images-v2/` and
`build/stage-a-cursor-acp-real-controls-v1/`; the audit command is
`python3 scripts/audit_cursor_acp_direct_images.py`.

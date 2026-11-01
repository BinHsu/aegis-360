# Stage A cross-view independent review (2026-11-02)

## Frozen input and scope

The six-case, 36-PNG snapshot and its prompt/attribution were frozen before
the local Qwen pilot and either external review. The snapshot-manifest SHA-256
is `b42d3ac43755045546547c2ded73d0cf1ce53856e18c94c28fbdef1760bbea7c`;
the Cursor send-manifest canonical SHA-256 is
`329eea642f3c18c65ea040d4db817dcd190e71822e0341aaf2ded62951448d85`.
The owner explicitly authorized Cursor and Claude for this Stage A review.
The hidden source/time key, local labels, Qwen results and far-context
interpretations were not in the image workspace. This is sampled-frame
review without audio or all-frame coverage.

## Cursor Grok 4.7 High

The one read-only Ask request used the verified Cursor account
`<redacted-account>` and model route `grok-4.7-high`; the init event named
`Grok 4.7 256K High`. The run ended with one success result after 389.225 s
API duration. Its 46 started and 46 completed tools were 44 image reads and
two globs, with no observed tool error or out-of-scope call. All 36 distinct
images were read. Raw event-stream SHA-256 is
`f119789d268ddde5a3227c93ebd1fd43fcb732828508a8502148266a4277b475`.
The output lists every six-image case set and gives concrete before/after
evidence. It calls all six centers `refuted` / `no_semantic_change`, matching
the six separately frozen local provisional labels and Qwen classes.

## Claude Opus 5.5 1M

Two first CLI attempts reached model `claude-opus-5-5` but failed before image
reads because the OAuth session was expired or inaccessible under an overly
minimal process environment. `claude auth login` restored the subscription
session. Payload-free probes confirmed the exact model, 1,000,000-token
context and the minimal macOS account fields needed for authentication. The
third separate run used plan permission, restricted file tools, safe mode,
no Chrome, no MCP and no session persistence from the same image workspace.
It completed with one non-error result. Its only tools were one relative
`Glob` and 36 `Read` calls, each for a distinct snapshot PNG. Raw event-stream
SHA-256 is
`999bca40a1c0fb76c8892ce3df0f92b7c385fa9af521341546a4244576d97310`.
The final answer used a fenced JSON object rather than the requested bare
JSON; its object parsed, covered all six cases and listed all images. It
agreed with the local/Grok no-change class on five centers. On case 04 it
returned `unassessable` / `abstain`, because the nearby blue motocross bike
changed relative position and two stills did not settle whether an overtake
occurred. This is a substantive uncertainty, not a failed image read.

| Case | Local provisional | Qwen | Grok | Claude |
| --- | --- | --- | --- | --- |
| 01 | no change | no change | no change | no change |
| 02 | no change | no change | no change | no change |
| 03 | no change | no change | no change | no change |
| 04 | no change | no change | no change | abstain |
| 05 | no change | no change | no change | no change |
| 06 | no change | no change | no change | no change |

Post-run rehashing confirmed all 38 snapshot files still matched their
frozen hashes and 0444 modes. A local bounded 149.000–150.875 s, 8-fps
cardinal-view contact sheet for case 04 shows continuous riding and the
same blue rider moving from near the camera to farther right. It does not
prove whether the changing race position counts as a center event. The
16-frame contact sheet remains on T7 under
`build/stage-a-crossview-case04-motion-v1/`, SHA-256
`9b30a73b8b706eda37c3670b763b01f2b16a5dd3848d5949b2079e2c6ceda6a4`.

## Decision

The Qwen cross-view candidate has reproducible negative-case feasibility
with independent corroboration on five clear centers and a disputed sixth.
No real story-change or capture-artifact positive exists in this holdout.
Neither a six-negative denominator nor agent agreement is Stage A acceptance
or human ground truth. Keep case 04 as disputed, do not tune on this set, and
freeze a positive-class evaluation path before considering Stage B.

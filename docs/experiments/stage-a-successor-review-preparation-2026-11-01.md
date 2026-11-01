# Stage A successor sampled-frame cross-review (2026-11-01)

**Result:** six new center cases were rendered and reviewed from a blinded sampled-frame packet. The one owner-coded Grok request completed, and all six center judgments agree with the local provisional review: one supported story change and five refuted center changes. These are agent judgments, not owner ground truth or a measured model accuracy set. No Stage A successor inference has run.

## Selection and freeze

The packet uses two centers each from the already acquired Bellpuig, Old Ghost Road and Skiing benchmark sources. It excludes the original six Stage A centers and the later cross-reviewed Old Ghost Road 43.1 s and Skiing 100.0 s centers, each with a ±30-second center neighborhood. One Old Ghost Road center is the highest remaining unlabeled candidate from the published 10-fps high-recall scene signal after exclusions; the other five are fixed source-specific lattice controls. The selection role and source/time key stay outside the reviewer snapshot on T7. This is a review set, not a balanced class distribution: no artifact positive has been established.

The source files match the SHA-256 values in `benchmarks/manifest.toml` before and after extraction. Six relative samples per case were rendered at −15, −5, −0.25, +0.25, +5 and +15 seconds. Each PNG is a 640×360 2×2 cardinal FFmpeg `v360` view at 110° horizontal FOV, with no audio. The first attempted render rejected a yaw value of 270° before writing a file; the corrected equivalent −90° completed. All 36 PNGs passed dimensions, nonflat-pixel, per-file hash and 0444 mode checks. Six local QA sheets were visually inspected. Local provisional labels were frozen outside the reviewer snapshot before the external review request.

The reviewer snapshot has 36 images, the exact prompt, and source attribution/licensing text, totaling 38 files and 16,336,992 bytes. Its SHA-256 file manifest is T7 `build/stage-a-successor-review-v1/snapshot-manifest.json`, hash `668b42468df47e790a0cdaf9a1ee0362645310fe7a1b452b09f9cabce4e3ad95`. The one-request Cursor CLI Grok 4.7 High send manifest is T7 `build/stage-a-successor-review-v1/send-authorization.json`, canonical manifest hash `1e960b066434cdbd65d1b1b17920b8cc897ae0bc7836278f59d9437a8a1fc8c5`. Owner code `823` authorized exactly this request and is consumed. The trailing `183` in the owner's reply had no matching payload and was not used. The hidden key, local labels and QA sheets stayed outside the snapshot. The exact account and prompt are in the send manifest, not in Git.

## Acceptance and limits

The completed review asked for all 36 images, a center support decision before class assignment, visual before/after evidence and explicit abstention if an image was unreadable. The route was Cursor CLI Ask mode, one request, read-only image tools, no shell, browser, web, MCP or outside-snapshot reads. Before launch, account `<redacted-account>`, model route `grok-4.7-high`, exact prompt, all 38 hashes/modes and destination were verified. The init event reported `Grok 4.7 256K High` and the isolated snapshot cwd. The event stream records 36 distinct image reads, 37 started and 37 completed tool calls (36 reads, one glob), no observed out-of-scope call or tool error, one successful result and an exact echoed prompt. All 38 frozen hashes and 0444 modes passed again afterward. Raw event stream SHA-256: `6aac2985d61f7b0ca3ece76828c54bd742aa73f0cdbda743aef406007a5dd1aa`.

| Anonymous case | Grok center status | Grok class | Local agreement | Concrete center-pair observation |
|---|---|---|---|---|
| 01 | refuted | no semantic change | yes | Continued helmet-camera ride on the same dirt track. |
| 02 | refuted | no semantic change | yes | Continued skiing on the same snowfield and tree line. |
| 03 | supported | story change | yes | Coherent switch from inside the wooden hut with people and signs to the exterior deck and mountain valley. |
| 04 | refuted | no semantic change | yes | Continued dirt-track riding with lean and parallax. |
| 05 | refuted | no semantic change | yes | Same hut deck, people and ridge immediately across center; far context differs. |
| 06 | refuted | no semantic change | yes | Continued skiing beside the same lift towers and trees. |

The Cursor request produced a final success event after about 316 seconds. The local Python supervisor then spun on EOF from the already exited child and was stopped by exact verified PID after the result was durably saved. The request was not retried. T7 `build/stage-a-successor-review-v1/run-v1/recovery-status.json` records the reconstruction from the raw stream; `tests/test_cursor_readonly_image_review.py` now exercises successful EOF closure and would time out on the old loop. The wrapper's exit 143 is a local cleanup defect, not a failed Grok result. No process remains active.

The packet omits intervening frames and audio. Some source intervals were seen in an earlier five-second whole-span review, but these six exact center labels were not used in the old six-packet Stage A model test. Agreement between two agent reviewers is provisional diagnostic evidence, not independent human or owner ground truth. No capture-artifact positive was found, so that class cannot be evaluated on this set. A fresh model treatment and scoring rule must be frozen before any Stage A successor inference; Stage B remains closed.

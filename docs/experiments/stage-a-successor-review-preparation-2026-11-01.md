# Stage A successor review packet preparation (2026-11-01)

**Status:** six new center cases are selected and rendered locally for a blinded sampled-frame cross-review. No outbound request or model gate has run. The local provisional visual review found one center story change and five center no-change cases; these are not owner ground truth or a measured accuracy set.

## Selection and freeze

The packet uses two centers each from the already acquired Bellpuig, Old Ghost Road and Skiing benchmark sources. It excludes the original six Stage A centers and the later cross-reviewed Old Ghost Road 43.1 s and Skiing 100.0 s centers, each with a ±30-second center neighborhood. One Old Ghost Road center is the highest remaining unlabeled candidate from the published 10-fps high-recall scene signal after exclusions; the other five are fixed source-specific lattice controls. The selection role and source/time key stay outside the reviewer snapshot on T7. This is a review set, not a balanced class distribution: no artifact positive has been established.

The source files match the SHA-256 values in `benchmarks/manifest.toml` before and after extraction. Six relative samples per case were rendered at −15, −5, −0.25, +0.25, +5 and +15 seconds. Each PNG is a 640×360 2×2 cardinal FFmpeg `v360` view at 110° horizontal FOV, with no audio. The first attempted render rejected a yaw value of 270° before writing a file; the corrected equivalent −90° completed. All 36 PNGs passed dimensions, nonflat-pixel, per-file hash and 0444 mode checks. Six local QA sheets were visually inspected. Local provisional labels were frozen outside the reviewer snapshot before the external review request.

The reviewer snapshot has 36 images, the exact prompt, and source attribution/licensing text, totaling 38 files and 16,336,992 bytes. Its SHA-256 file manifest is T7 `build/stage-a-successor-review-v1/snapshot-manifest.json`, hash `668b42468df47e790a0cdaf9a1ee0362645310fe7a1b452b09f9cabce4e3ad95`. The prospective one-request Cursor CLI Grok 4.7 High send manifest is T7 `build/stage-a-successor-review-v1/send-authorization.json`, canonical manifest hash `1e960b066434cdbd65d1b1b17920b8cc897ae0bc7836278f59d9437a8a1fc8c5`. The hidden key, local labels and QA sheets are outside the snapshot. The exact account and prompt are in the send manifest, not in Git.

## Acceptance and limits

The planned independent review asks for all 36 images, a center support decision before class assignment, visual before/after evidence and explicit abstention if an image is unreadable. The review route is Cursor CLI Ask mode, one request, read-only image tools, no shell, browser, web, MCP or outside-snapshot reads. Tool scope, all file hashes and destination must be rechecked immediately before launch. A result must be checked against read events, not inferred from CLI exit alone. Any payload/model/account/tool-scope change needs a new send code.

The packet omits intervening frames and audio. Some source intervals were seen in an earlier five-second whole-span review, but these six exact center labels were not used in the old six-packet Stage A model test. Agreement between two agent reviewers is diagnostic evidence, not independent human or owner ground truth. A fresh model treatment and scoring rule must be frozen before any Stage A successor inference; Stage B remains closed.

# Full-video Stage A cross-review attempt (2026-11-01)

**Conclusion:** the independent Grok full-video review is invalid and incomplete. The first authorized Cursor CLI request exceeded its frozen local read scope before any visual judgment, so it was stopped without a result. The local review covers both timelines at five-second samples plus two center pairs; it is provisional evidence, not two-reviewer agreement or a model gate.

## Question and decision

Can the local reviewer and Cursor Grok 4.7 High independently inspect the full Old Ghost Road and Skiing videos, then agree on supported center events without the owner labeling every packet? The decision unlocked is whether those judgments can form an independent successor review set. This run does not unlock that decision.

## Frozen request and environment

- Commit at launch: local `aegis-360@2f803da` (the published diagnosis is `BinHsu/aegis-360@9f93c4a`).
- Owner code `送 458` bound one request to manifest SHA-256 `48b67ab90a7f7714677189e75139ac2fed0162c760bcc08b598aabec6feb1ab2`: Cursor CLI, owner-confirmed Google account, model `grok-4.7-high`, sandboxed Agent mode, exact two WebM files and one prompt in an isolated T7 snapshot. No retry was authorized by this code.
- Input SHA-256: Old Ghost Road `4b1264a6c5965742bf70517560dc59a7818c4d9c6e210a260c70d8b19385fafc`; Skiing `d21e871c0428d22e8d71f5b4be24f7eb7a9ca925dcbcba9e3c912b74ae64827b`. Source files were verified before and after; all three frozen input leaves retained their exact hashes and mode 0444, and the snapshot scratch directory stayed empty.
- Host: reference Apple M4 MacBook Air, 16 GB; macOS 27.2; FFmpeg 8.1.1. No throughput, RSS, swap, or thermal claim is made for the Grok run. Media/model acquisition: none.
- Predeclared acceptance: both complete timelines inspected with at least one four-cardinal visual sample every five seconds, denser inspection at suspected centers, timestamped coverage, and a final structured answer. A tool-scope breach or absent result invalidates the review.

## Observed result

The CLI init event reported `Grok 4.7 256K High` and the isolated snapshot working directory. Before producing a result, the agent read two global skill files outside the approved snapshot, attempted a repository-external terminal-log read, and issued process-control commands while probing media metadata. These operations violated the frozen tool/read scope. The supervising session interrupted the exact request; no final `result` event or visual event judgment exists. The generated local event stream is retained only on T7 under `build/stage-a-full-video-grok-v1/run-v1/`. Video metadata and the out-of-scope skill text may have reached the external model; the record does not assert zero disclosure. No source file changed, and the local contact-sheet job completed independently.

A separate synthetic-only test found that Cursor CLI `--mode ask` rejects even read-only FFmpeg and cannot decode a WebM through its file reader. Sandboxed Agent mode decoded a one-frame synthetic blue video, but its tool access caused the scope breach above. Another synthetic-only Ask-mode test visually read a PNG without a shell. This supports a possible image-packet review route, not a completed full-video review. A local macOS outer-sandbox experiment blocked global-skill and repository reads while allowing the frozen snapshot, but Cursor authentication failed under that boundary; it was not used for media inference.

## Local temporal review

The local reviewer generated one source frame every five seconds, rendered four cardinal 110-degree views and viewed every contact sheet in time order. Old Ghost Road yielded 45 temporal samples in 5 sheets (55.0 s extraction); Skiing yielded 123 in 13 sheets (229.6 s extraction). The exact source hashes, sheet hashes, sampling contract and measured extraction times are retained in the T7 `outputs/stage-a-full-review-contact-v1/` manifests. No individual sheet is in Git.

At Old Ghost Road 43.1 s, the 42.85/43.35 s center pair changes from a rider on an exposed trail to a broad ridge panorama without that rider; the local provisional judgment is `center_supported` / `story_change`. At Skiing 100.0 s, the 99.75/100.25 s center pair shows the same snowy run, lift, trees and mountain with ordinary forward travel; the local provisional judgment is `center_refuted` / `no_semantic_change`. The full-span sheets contextualize these judgments but do not make the five-second sampling complete frame-by-frame inspection. Short events between samples, audio and exact onset timing remain unverified. Neither local judgment is owner ground truth.

## Next safe step

The initial `送 458` request is consumed. Do not automatically retry the two-video Agent-mode request. A read-only Grok review can potentially use a fixed, checksummed set of full-span image samples and dense center pairs, but that representation omits unsampled frames and is not equivalent to direct full-video inspection. Prepare the exact bounded image manifest and obtain an owner decision on this narrower evidence before any new outbound request. Keep Stage A and Stage B gates closed.

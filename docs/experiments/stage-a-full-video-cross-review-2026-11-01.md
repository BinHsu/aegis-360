# Full-video Stage A cross-review attempt (2026-11-01)

**Conclusion:** the first Grok full-video request was invalid, but a separately authorized read-only review of 26 fixed images completed. Local and Grok sampled-frame reviews agree at both checked centers. This is two-reviewer agreement over five-second visual samples and two dense center pairs, not complete frame/audio coverage or a model gate.

## Question and decision

Can the local reviewer and Cursor Grok 4.7 High independently inspect the full Old Ghost Road and Skiing videos, then agree on supported center events without the owner labeling every packet? Direct full-video review failed the tool-scope gate. The owner then authorized a narrower fixed-image request; its two center judgments agree, but the sampled coverage cannot establish all full-video events or an independent model holdout.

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

## Authorized sampled-frame Grok review

After the invalid video request, the owner supplied `780` for one frozen Ask-mode request to Cursor CLI account `<redacted-account>`, model `grok-4.7-high`. The manifest SHA-256 was `e0441f535aaf6defcfc8deecd75a891dbd549255e8f26b07702b2d1a711c5ab0`. The exact payload was 18 five-second contact sheets (Old Ghost Road 5, Skiing 13), eight center stills, and one prompt, 86,802,056 bytes total, under T7 `build/stage-a-grok-readonly-images-v1/snapshot/`. All 27 file hashes and 0444 modes passed before and after. The request used `--mode ask --sandbox enabled --trust`; its supervisor would stop shell, web, MCP, or outside-snapshot reads. The event stream records 26 distinct images read, 37 tool calls each started/completed, one final `result`, exit 0, and no observed tool-scope violation. Elapsed time was 674.4 s. Raw image payload, prompt and result stay on T7 in `build/stage-a-grok-readonly-images-v1/run-v1/`.

Grok reported all 18 sheets readable: 45 Old Ghost Road samples (0–220 s) and 123 Skiing samples (0–610 s), plus all eight center images. It labeled Old Ghost Road 43.1 s `center_supported` / `story_change`: the 42.85 s view has a close rider on a narrow grey-sky tussock trail, while the 43.35 s view has a bright open ridge without the rider across the four cardinal views; the new state persists at 45, 50 and 58.1 s. It labeled Skiing 100.0 s `center_refuted` / `no_semantic_change`: the 99.75/100.25 s pair retains the same groomed run, lift, peak, building and pole with only forward movement. Both judgments agree with the independent local visual review. The far images were used as context, not as proof of an exact center event.

The review also described visible Old Ghost Road progression through trail, ridge, hut, waterfall/river and bridge, and Skiing progression through varied slopes while the skiing activity continues. These are sampled observations only. Grok explicitly identified intervals where five-second sampling misses transitions, including Old Ghost Road 40–45 s and Skiing 495–500 s. Unsampled short events, exact onset times, audio, and frames after the final samples remain unchecked. Agreement here is not owner ground truth or measured general model accuracy.

## Next safe step

Both `送 458` and `780` requests are consumed. Do not retry either request automatically. Use the agreed centers as diagnostic evidence, then freeze a source-diverse successor review pack outside the exposed six centers and their ±30-second neighborhoods. Check guided field-choice rankings and obtain independent labels before a new model gate. Keep Stage A and Stage B gates closed.

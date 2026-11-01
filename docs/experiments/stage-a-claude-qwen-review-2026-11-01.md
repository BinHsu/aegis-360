# Stage A Qwen acquisition cross-review (2026-11-01)

One owner-coded (`195`) tool-free Claude Code request used exact
`claude-opus-5-5` on the first-party account, with 1M context, a frozen
26,983-byte payload and manifest SHA-256
`f7a18a91923d4e21ae8c665db14e2e3307c9e7938b53fc83a3db74949deb4078`.
The payload contained nine labeled code/hash/result items, no weights or
media. The CLI returned one successful turn, no permission denials,
subagents or web searches, in 87.124 seconds. The raw JSON SHA-256 is
`6b374f8424bd68113b7c7d16d6f2c580e72bd8e6becb50fab4a45619bb5ac425`
and remains on T7. Its list-price usage estimate was USD 0.288; the signed-in
account was an existing Claude Max subscription. No request was retried.

Claude's strongest valid concern was that our first 16 SHA-256 values were
only hashes of received bytes. We then made an explicit HEAD-only check at the
same pinned Hugging Face revision. All 16 local byte sizes and content IDs
matched upstream metadata: two large Xet files matched SHA-256 and 14 small
files matched their Git blob SHA-1 IDs. The result JSON SHA-256 is
`9af979a6c4d813b8b78ca8dacb4ebeac90b8b30e9c58002782a3519dcec2db2a`
under T7 `build/stage-a-qwen-upstream-content-v1/`.

Claude also noted that the load result alone did not bind the model files,
source, binary and Metal library. A post-load audit rehashed all 16 files,
matched the corrected Swift source to the build's copied source and status,
matched the binary and pinned Metal library, and confirmed the built
`Load.swift` hash equals the pinned 3.32.3 source. Its result SHA-256 is
`a520374e55b90e4dc9d7ec214cc5e426de214793c558d37083b13c8cd1f694c6`
under T7 `build/stage-a-qwen-load-audit-v1/`. This is current post-load
identity evidence, not a timestamped in-process attestation. The next
inference runner must perform its own immediate preflight.

The loader excerpt sent to Claude omitted its caller. Local inspection of
the pinned `Load.swift` confirmed `safetensorWeightURLs` chooses
`indexedWeightURLs(...) ?? conventionalWeightURLs(...)` and
`topLevelSafetensorURLs` filters by `.safetensors`. The actual source hash is
recorded in the post-load audit. This supports the stale-index fallback;
the load pass additionally exercised it.

Claude suggested a new owner code for adding Hugging Face's
`us.aws.cdn.hf.co` redirect. The owner code authorized the bounded acquisition
from the pinned public repository into the fixed T7 destination, with adaptive
recovery inside its 4-GiB cap. Hugging Face documents that CDN as part of
normal model delivery. No files, purpose, account or destination changed, so
the redirect correction stayed within the approved objective. The downloader
checks the final redirect host; intermediate hops were not separately logged.
No private repository payload was sent by the downloader, and upstream IDs
now match all resulting files. Tightening every-hop redirect checking is a
future downloader improvement, not grounds to discard this result.

The load probe's 2.0-GB host-wide swap rise needs attention during inference.
Its 0.99-GB sampled RSS is not total unified memory. Model load does not show
pixel processing, full tensor materialization or semantic accuracy. Before
any real-media inference, run a frozen Qwen synthetic sensitivity gate with
immediate input/runtime hash checks, network denial, bounded resources and
output-write confinement. The six new labels remain provisional agent
agreement. Stage B remains closed.

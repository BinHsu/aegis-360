# Stage A cross-view fresh sampled-frame holdout (2026-11-02)

## Selection frozen before rendering

The Qwen cross-view relation prompt passed four synthetic controls, but the
six previous real-pilot cases are exposed. Freeze six new centers using a
fixed source-specific lattice: three Bellpuig, two Skiing and one Old Ghost
Road. The exact source/time key stays in a T7 `hidden-key.json` outside the
review snapshot and is never passed to Qwen or an external reviewer. The
selection is implemented in `scripts/prepare_stage_a_crossview_holdout.py`.
Every center is more than 30 seconds from all original Stage A diagnostic
centers, the two earlier cross-reviewed centers and the six prior pilot
centers for that source. This fixed lattice is not signal-ranked or
class-balanced; it may contain no story or artifact positive.

Verify benchmark source hashes against `benchmarks/manifest.toml` before
and after extraction. Render six anonymous 640×360 2×2 cardinal-view PNGs
per case at −15, −5, −0.25, +0.25, +5 and +15 seconds, using the established
FFmpeg `v360` filter and 110-degree horizontal FOV. Keep attribution and
license text in the reviewer snapshot. Record PNG dimensions, hashes and
0444 modes. Inspect all six QA sheets and center pairs locally, then freeze
local provisional center-support/class judgments before any external review
or Qwen inference. Disagreements require adjudication. This is sampled-frame
visual coverage without audio.

External Grok review of the 36-PNG snapshot is a new outbound payload and
requires a concrete file manifest, account/model/tool scope and a fresh
owner send code under repository policy. No prior code covers it. Qwen
inference and class scoring must be frozen independently of reviewer labels.
If the set lacks a class positive, report that class untested and do not
claim a full Stage A pass.

## Result

The six cases rendered from the already acquired three benchmark sources.
Independent snapshot audit found exactly 36 PNGs and two text files,
18,155,202 B total, all matching the frozen file hashes and 0444 modes;
each PNG is 640×360. Snapshot-manifest SHA-256 is
`b42d3ac43755045546547c2ded73d0cf1ce53856e18c94c28fbdef1760bbea7c`.
The renderer's initial console count of 37 "images" included attribution;
the script's reporting expression was corrected without rerendering or
changing the snapshot. Six QA sheets were created under T7 and all six sheets
and twelve center images were visually inspected.

The local provisional assessment was frozen separately on T7 before Qwen
inference. All six center pairs were classified `center_refuted` and
`no_semantic_change`: continued dirt-track riding (three cases), continued
skiing (two) and the same waterfall/rider context (one). These are local
agent judgments on sampled frames, not an independent Grok or human result.
The set supplies no positive story or artifact case. The hidden source/time
key and local judgments stayed outside the reviewer snapshot and model
requests. The Qwen negative pilot result is recorded separately.

A fresh one-request Cursor/Grok 4.7 High send manifest was prepared but no
review payload was sent at this checkpoint. It binds the exact 38 snapshot
files (36 PNGs plus prompt and attribution), 18,155,202 B, account
`<redacted-account>`, model route `grok-4.7-high`, Ask-mode read-only tool
scope and no retry. Canonical manifest SHA-256 is
`329eea642f3c18c65ea040d4db817dcd190e71822e0341aaf2ded62951448d85`.
The full manifest remains on T7 in `build/stage-a-crossview-holdout-v1/`.
The owner then explicitly authorized Cursor and Claude for this review;
both independent results are recorded in
`stage-a-crossview-independent-review-2026-11-02.md`. Cursor CLI account login was restored through
the normal Google-signed-in browser flow and verified by an unsandboxed
payload-free `cursor-agent status` check. An earlier sandboxed status check
reported not logged in because it lacked access to the CLI's stored token.

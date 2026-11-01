# Project status

## Current conclusion

The first guided SmolVLM2 Stage A candidate remains **rejected**: two serial
six-packet known-label runs completed 12/12 and were byte-identical per packet,
but only 3/6 labels matched. `BinHsu/aegis-360@9f93c4a` is published and its
exact-SHA `validate` CI check passed. The six packets are now diagnostics, not
an independent holdout.

A 2026-10-31 error audit found a clear model observation miss at the Old Ghost
205.6-second bridge boundary, a likely false artifact claim at its 132.4-second
no-change center, and a label/time-scale mismatch at Skiing 200 seconds. On
two frozen synthetic inputs, guided outputs collapsed to identical false
artifact observations, including six byte-identical frames. Unguided outputs
differed and raw first-token logits differed under the same prompt tokens.
Thus pixels affect the model computation; the guided value selection and
prompt semantics remain unresolved. A 2026-11-01 bounded synthetic choice
trace found that the wrong field values already lead in the model's raw
scores at legal first value tokens, with no active decoding bias. The
trace reproduced the prior output byte for byte; it does not measure
real-media accuracy. See
`docs/experiments/stage-a-guided-error-localization-2026-10-31.md` and
`docs/experiments/stage-a-guided-choice-trace-2026-11-01.md` and
`docs/design/stage-a-error-successor-2026-10-31.md`. The frozen center-focused prompt v2 corrected the static false-artifact claim but missed the palette change and is rejected. Two subsequent center-pair representations also failed before real-media inference: the pinned processor refused two standalone images, and a supported two-frame video produced a noncanonical abstention on static input; palette tests were unexecuted. A one-field two-frame probe and a supported single-image composite each returned byte-identical `same` JSON on static and changed-palette inputs. See `docs/experiments/stage-a-center-prompt-v2-sensitivity-2026-11-01.md`, `docs/experiments/stage-a-pair-representation-2026-11-01.md`, `docs/experiments/stage-a-palette-probe-2026-11-01.md` and `docs/experiments/stage-a-palette-composite-2026-11-01.md`. Stage B remains gated.

A 2026-11-01 local whole-span five-second visual sweep covers both videos. The first owner-approved Cursor Grok full-video request was stopped after tool reads exceeded its frozen input scope. A separately authorized read-only Grok review of the fixed 18 contact sheets and eight center images completed and agrees with the local judgments at Old Ghost Road 43.1 s (`story_change`) and Skiing 100.0 s (`no_semantic_change`). A newer six-case, three-source blinded sampled-frame review also completed with 6/6 local/Grok center-class agreement: one supported story change and five refuted center changes. This is agent agreement over sampled frames, not human ground truth, full-frame/audio coverage or a model accuracy gate. No artifact positive or successor inference result exists. Stage A and Stage B remain closed. See `docs/experiments/stage-a-full-video-cross-review-2026-11-01.md` and `docs/experiments/stage-a-successor-review-preparation-2026-11-01.md`.

## Accepted evidence

- Public benchmark provenance and licensing are recorded; media, models,
  pixels and generated video remain outside Git.
- FFmpeg `v360` geometry, camera paths, audio/timestamp handling and mechanical
  render gates have synthetic and bounded real-media coverage.
- Old Ghost Road conversation-group framing is owner accepted. It proves
  bounded nonidentity group composition, not active-speaker inference.
- Gaudeamus planned v5 is owner accepted for one role-bound audience reaction.
- Hundra is a held-out rejection: its primary view beats the obscured reaction
  proposal.
- SmolVLM2 2.2B MLX BF16 is accepted only as a bounded group-vs-not-group
  gate; fine context, mouth-motion and orientation fields are unusable.
- Whole-video sparse events, closed semantic packets, typed boundaries,
  segment relevance, candidate utility, continuity utility and DP planning are
  separate checksummed authorities.
- Chronology remains the fallback. Temporal reordering is not authorized.

## Canonical analysis proxy

- The closed config fixes Matroska/FFV1, 960x480, yuv420p, 10 fps CFR, SAR 1:1,
  video-only output, two threads and exact filter order.
- The atomic builder refuses overwrite, checks the source before and after,
  validates whole-container stream count, records rational timeline mapping,
  validates the exact manifest, and only then renames the bundle into place.
- The 380–440-second gate is 60.000 seconds and 85,943,004 bytes. Two proxy
  decodes and a direct-source decode match frame for frame.
- The full Skiing proxy is 616.400 seconds, 6,164 frames and 1,003,334,254
  bytes. Acquisition took 249.783 seconds; two decoded-frame digest runs match.
- The proxy contains external pixels and is never committed. It grants no
  semantic, story-boundary, camera-path or render authority.

## Visual-state and proposal freeze

- `aegis360.visual-state-features.v1` streams 96x48 RGB frames with a fixed
  16-frame history and emits luma, spatial, color, edge and five/15-second
  descriptors. It retains no decoded pixels.
- The real artifact contains 616 rows, is 859,874 bytes, and has SHA-256
  `81c92d89cc51190145e89fd5d02a95c5e480794fa22e0127dafd84b9391b2c91`.
  An independent repeat is byte-identical.
- A real run corrected the FFmpeg `fps=1` count oracle from ceil to frozen
  near-rounding semantics. The rejected attempt published no artifact.
- The proposal config compares complete half-open 20-sample states on either
  side of a 20-second guard, subtracts within-state dispersion, and requires
  `max(0.08, median + 3*MAD)`. It never backfills to six.
- Local maxima use a 10-second radius, earliest plateaus and 45-second greedy
  separation. Every peak retains an explainable rejection/emission audit.
- The blind protocol and numeric policy were fixed before any real feature
  value, peak or timestamp was inspected. A proposal grants review scope only.
- The one frozen execution emits review-only proposals at proxy seconds 46 and
  297. A qualified peak at 337 is suppressed by the 45-second separation rule.
- Deterministic unlabeled controls resolve to seconds 200, 140 and 460 without
  pixel, feature, label or hidden-key inspection.
- Two fresh-context reviewers agree on all five outcomes: both proposals are
  `no_semantic_change`; the second-200 control alone is `story_change` from a
  populated lift/station area to an open slope.
- The exact private/public projection and sanitized transient renderer expose
  no time, cardinal geometry, score, proof hash or proposal/control role.

## Planner contract

`aegis360.typed-global-story-plan.v1` accepts only the typed timeline route and
requires one closed utility per ordered segment plus complete continuity, grid
and policy inputs. It rejects malformed/extra structures, invalid lineage,
partial observed candidate coverage, and forged producer authority. Any
segment or edge abstention disables production eligibility.

Policy-v1 semantics are intentionally explicit:

- chapter and within-chapter labels share the same numeric switch gate;
- `minimum_dwell_seconds` means destination-segment duration, not accumulated
  time held since the previous switch;
- minimum advantage is a pre-cost local pruning rule;
- closing hold retains the incoming view;
- one fixed plus spherical-angular cost is charged once per actual switch.

Changing the first three items requires measured evidence and a new policy
version; they must not be silently reinterpreted.

## Current limitations

- Motion onset has full-source evidence but does not recover gradual story
  chapters; it cannot remain the sole segmentation proposal source.
- The rejected 386-second onset demonstrates one false positive class, not a
  calibrated general onset detector.
- No real benchmark proves identity through occlusion, view handoff or an ERP
  seam. Geometry, faces and mouth motion must not manufacture identity.
- Group framing and reaction editing each pass only bounded cases; neither is
  a general director.
- SmolVLM2 500M and the 2.2B pairwise editorial adapter remain rejected.
- Flat post-warp stabilization is not the primary comfort solution, and source
  shake versus intentional motion still requires segment-aware treatment.
- The numeric planner emits decisions, not renderer commands. A separate
  validated adapter remains required before any production render.
- Proxy RSS, swap and thermal behavior were not measured; only elapsed time,
  bytes, metadata, hashes and decoded-pixel equivalence are established.
- Compact visual-state rows grow linearly at one row per second. Frame memory
  is bounded, but arbitrary-duration constant-memory JSON is not established.
- The absolute proposal score floor of 0.08 is a pre-data hypothesis, not a
  calibrated probability or accepted chapter threshold.
- The frozen persistent-state proposal policy misses the observed second-200
  change and emits two observed negatives. It is rejected as a chapter detector;
  this five-packet result is not a calibrated precision/recall estimate.
- Numeric audit shows RGB palette shifts dominate 46/297 while the station-to-
  slope change at 200 has weak coarse structure. The reciprocal 297/337 peaks
  are one A→B→A visual excursion, which separation does not model.
- The frozen structural contrast primary passes: chapter event 0008 scores
  0.15776835 versus within-chapter 0005 at 0.08512510. The report-only
  correlated 0018/0019 pair reverses, so only blind replication is permitted.
- Blind replication adds an independent reversal: the 205.6-second unanimous
  story change scores below the 132.4-second unanimous no-change packet.
  Viewpoint and spatial rearrangement remain confounds after cyclic alignment.

## Active acceptance gate

The structural blind replication is rejected. Reviewers agree on all eight
packets with 6:2 story/no-change classes, but minimum story score
0.04363508 is below maximum no-change score 0.06806761. This descriptor is not a
monotonic story-change ranker and grants no boundary, camera or render authority.

The sparse story schema, binder, role-neutral projection and closed media-tree
gate have executable coverage. The audited runner has bounded capture and
retained asset proof; public invocation authority remains closed.
The native launcher uses a bounded length-prefixed pipe and locally hashes
the exact policy bytes before `sandbox-exec -p`; the unchanged synthetic matrix
passed this transport on the host. The OS backend proof is explicitly limited to
readonly/restricted APFS vnode facts and does not claim cryptographic SSV
attestation or eliminate the pathname-exec gap. Its private retained proof now
passes independent ABI/parser/identity audit. A private launcher/backend binding
also passes lifecycle/provenance audit but public authority APIs remain closed.
A registry-backed facade creates both proofs internally without caller-provided facts.

Three independent macOS reviews reject signed App Sandbox and a bare VM for
the frozen v1 contract. Deprecated Seatbelt remains a host-bound feasibility
candidate. The operation-level contract hashes exact policy-input bytes,
enumerates system reads and sentinels, and limits post-bootstrap exec denial.
No capability authority is granted by these clarifications.

The synthetic Seatbelt harness now classifies the final host candidate
`feasible` on macOS 26.5.2/arm64 after two exact dyld-log-driven literal read
allowances. All allowed, forbidden, socket, side-effect and process-group checks
close; the sole canonical renderer's host policy SHA-256 is `847d44bf…8c91`.
This remains primitive feasibility only. Retained runtime/backend proofs and
the candidate renderer grant no installed-policy or invocation authority.

Before asking the owner to view a result, agent pre-review must establish that
the planned output differs materially, preserves image quality, and answers a
specific directing question. No new video is currently awaiting owner review.

## Verification
- Local portable discovery on macOS 27.0.1: 947 tests, 97 skipped,
  no errors. The installed SDK names the additional ARM64E_X1 slice; the
  parser validates both slices, and the retained host proof passes. Native
  invocation authority remains closed. See
  `docs/experiments/sparse-story-os-backend-arm64e-x1-2026-10-18.md`.
  Earlier host-gate and mutation evidence is retained in its experiment record.
- The private retained session and ordered 37-case result pass native host gates;
  scheduled packet receipt/peers pass two host tests. Aggregate authority remains closed.
  Private 33-row capture rebuild, bundle trust rejection and fresh native
  stdout repeats pass host gates.

## Next action
A fresh six-case sampled-frame holdout has 36 audited PNGs. The frozen Qwen
cross-view candidate matched six local provisional no-change labels in two
serial runs; all 12 repeated outputs were byte-identical. Grok independently
agreed on six no-change centers. Claude Opus 5.5 agreed on five and abstained
on case 04 because a nearby motocross rider's relative position changes.
A bounded 16-frame local strip shows continuous riding but does not settle
whether this is an overtake event. Keep that center disputed. The real
story-change and capture-artifact positive classes remain untested; freeze a
positive-class evaluation path before reconsidering Stage A. Stage B stays
gated. See `docs/experiments/stage-a-crossview-independent-review-2026-11-02.md`.

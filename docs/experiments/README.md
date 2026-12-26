# Experiments

Status: Active index

Experiments answer feasibility questions; they do not silently establish
architecture decisions. Each record states its own execution status; an
experiment protocol is not evidence until it records an actual run. Record raw
artifacts under the configured external data root and commit only compact,
privacy-safe summaries when results exist.

## Experiment index

- `stage-a-visual-scene-v1-2026-11-11.md`: completed Claude granularity review,
  isolated 10-call development screen and unresolved system-swap caveat.
- `stage-a-visual-scene-replication-v1-2026-11-11.md`: four new pairs
  from familiar sources; independent review agrees 4/4, Qwen matches 8/8 calls.

- `analysis-proxy-60s-protocol.md`: lossless 960x480/10-fps FFV1 bundle
  contract, bounded direct-source pixel equivalence, full Skiing acquisition,
  timestamp lineage, atomic publication, and external-pixel lifecycle.
- `skiing-visual-state-features-v1-2026-09-06.md`: deterministic 1-fps
  low-cost visual-state acquisition, real FFmpeg count correction, byte-stable
  full Skiing output, and proposal-policy blindness boundary.
- `geometry-validation.md`: coordinate, seam, pole, FOV and interpolation
  correctness.
- `ffmpeg-v360-dynamic-path.md`: installed `v360` command semantics, quality,
  timestamps and iteration cost.
- `ffmpeg-v360-runtime-pose-regression-2026-07-23.md`: synthetic evidence that
  a single first-frame yaw update matches a static pose while repeated runtime
  yaw updates on FFmpeg 8.1.1 can become path-dependent.
- `perception-projection-comparison.md`: ERP versus overlapping viewport
  perception/tracking.
- `perception-review-annotations.md`: privacy-safe manual review schema for
  fixed-timestamp four-viewport perception evidence.
- `perception-environment-probe-2026-07-23.md`: installed runtimes and
  acceleration surfaces available for the first perception backend.
- `apple-vision-real-frame-gate-2026-07-23.md`: synthetic and Old Ghost Road
  single-frame Apple Vision bootstrap evidence.
- `apple-vision-review-pack-2026-07-23.md`: local-only fixed-sample contact
  sheets and privacy-safe index prepared for human candidate review.
- `apple-vision-tracking-gate-2026-07-23.md`: bounded synthetic and
  Old Ghost Road `VNTrackObjectRequest` continuity evidence.
- `apple-vision-tracking-batch-gate-2026-07-23.md`: manifest-driven,
  privacy-safe aggregation of several bounded tracking clips.
- `apple-coreml-semantic-detector-contract-2026-07-29.md`: acquired model,
  checksum, Core ML/Vision recognized-object and privacy-safe synthetic gate.
- `apple-coreml-semantic-detector-smoke-2026-07-29.md`: fixed-five
  multi-viewport natural-image person/bicycle seed evidence and visual audit.
- `coreml-seeded-vision-tracking-2026-07-29.md`: isolated versus crowded
  short-sequence box continuity and identity limitation.
- `native-detector-refresh-trace-2026-07-29.md`: viewport-aspect correction,
  exact-timestamp detector refresh and fail-closed visual audit.
- `yolox-coreml-stream-cadence-2026-07-30.md`: one FFmpeg raw-video stream,
  one Core ML model load, cadence decomposition and comparison with
  exact-timestamp process-per-frame refreshes.
- `yolox-multiview-semantic-events-2026-08-02.md`: privacy-safe six-view
  person/bicycle event schema and bounded 30-second Old Ghost Road acquisition
  evidence.
- `semantic-seeded-vision-lifecycle-2026-08-06.md`: automatic semantic
  acquisition-to-Vision seed, visual continuity audit, Core ML refresh and
  lifecycle integration on one bounded isolated person.
- `vision-face-composition-probe-2026-08-09.md`: stable face-based vertical
  composition evidence and the real-scene rejection of single-face framing.
- `apple-sound-reaction-gate-2026-08-15.md`: closed offline applause evidence,
  conservative reaction intervals, and live-scene availability limits.
- `smolvlm2-500m-context-gate-2026-08-11.md`: acquired MLX model, M4/16 GB
  feasibility and rejection after three closed-output protocols failed.
- `smolvlm2-2.2b-context-gate-2026-08-13.md`: constrained four-frame group
  selection across two sources, fixed-input repeatability, and a held-out
  landscape context-selection failure.
- `smolvlm2-2.2b-reaction-gain-gate-2026-08-15.md`: closed pairwise comparison
  rejection after the model abstained on both positive and negative cases.
- `event-timeline-v1-2026-08-16.md`: checksummed reaction-candidate timeline
  across two sources, with view availability but no imported editorial labels.
- `event-review-packet-v1-2026-08-16.md`: five-anchor sparse review manifests
  with boundary-aware context and availability-filtered candidate references.
- `transient-event-review-media-2026-08-16.md`: bounded silent frame rendering,
  adapter handoff, failure propagation and verified temporary-media cleanup.
- `ffmpeg-scene-change-events-2026-08-16.md`: privacy-safe scene-score peaks,
  visually rejected 4-second NMS, retained 10-second NMS and 5K VP9 limitation.
- `multi-signal-timeline-review-v2-2026-08-16.md`: neutral signal fusion,
  eight-frame cardinal review packets and verified transient-media cleanup.
- `scene-story-context-v1-2026-08-23.md`: multi-cadence boundary correction,
  bounded 30-second cardinal context and closed source-context story labels.
- `story-segment-view-relevance-v1-2026-08-23.md`: boundary-partitioned shot
  scopes, three-composite packets and observed/abstained candidate evidence.
- `whole-film-chapter-map-v1-2026-08-23.md`: exact signal-level chapter
  accounting before any temporal-reordering authorization.
- `exact-signal-story-review-v1-2026-08-23.md`: disambiguated six-anchor story
  packets for every retained scene signal.
- `prefix-foreshadow-plan-v1-2026-08-23.md`: one bounded future copy followed
  by the complete chronological body, plus its short editorial review pair.
- `blind-director-intent-protocol-v1-2026-08-23.md`: non-leading intent recall,
  contamination handling and hidden-key scoring.
- `skiing-continuity-transition-v1-2026-08-24.md`: packet-bound narrative
  association and transition utility for the rejected Skiing A.
- `skiing-gradual-chapter-blind-protocol-2026-09-06.md`: frozen blind protocol
  for low-cost gradual chapter proposals, precommitted controls and prior
  Skiing motion-onset hard negatives.
- `skiing-gradual-chapter-proposals-v1-2026-09-06.md`: pre-data freeze hashes,
  the single frozen proposal result, deterministic controls and the semantic
  review boundary.
- `structural-chapter-labeled-contrast-v1-2026-09-06.md`: precommitted
  color-independent structural ordinal contrast and synthetic A→B→A episode
  gates using exact pre-existing Old Ghost Road evidence.
- `structural-chapter-blind-replication-v1-2026-09-06.md`: staged, label-free
  within-source replication beginning with a self-proving selection policy.
- [Launcher timeout](sparse-story-launcher-timeout.md) covers cancellation, session checks and cleanup limits.
- `sparse-story-semantic-successor-v1-2026-09-07.md`: model-neutral closed
  activity/context observations, deterministic nuisance-aware binding, bounded
  feasibility and four-source held-out gates after structural-score rejection.
- `semantic-lifecycle-planning-gate-2026-08-02.md`: multi-lifecycle candidate
  timeline, termination/fallback contract, renderer-aware planning-only pose
  differentiation and the forward-context FOV false-positive correction.
- `vision-spherical-dedup-wiring-2026-07-23.md`: fixed-five Vision JSON
  ingestion, spherical dedup report, and neutral perception-to-planner wiring.
- `planner-baselines.md`: fixed, greedy and global directing comparison.
- `m4-air-sustained-performance.md`: memory, swap, thermals and sustained
  throughput on the reference machine.
- `benchmark-projection-validation.md`: source/container/manual projection
  evidence and the per-asset accept-or-override gate.
- `duration-ladder-protocol.md`: nested 30/60/180/300-second comparison
  contract with per-asset eligibility and three required outputs.
- `first-auto-directed-slice.md`: first real-media vertical-slice gate from
  bounded Vision sequence evidence through greedy camera path and the three
  duration-ladder review artifacts.
- `rendered-flat-shake-probe-2026-07-23.md`: dependency-light paired
  screen-space translation/jitter protocol for fixed versus auto renders and
  leading versus trailing windows.
- `real-erp-multiview-motion-2026-07-26.md`: analysis-only Old Ghost Road
  25–30 second spherical source-motion evidence at bounded sampling rates.

- `stage-a-full-video-cross-review-2026-11-01.md`: local and Grok agreement on sampled whole-span visual evidence and two center pairs; direct full-video review remained invalid.
- `stage-a-guided-choice-trace-2026-11-01.md`: bounded synthetic legal-token ranking trace that localizes the guided v3 repeated false-artifact choice to model scoring under the frozen prompt.
- `stage-a-successor-review-preparation-2026-11-01.md`: six-case blinded sampled-frame packet, frozen Grok send scope, verified 6/6 local/Grok agreement and supervisor EOF recovery; no model inference result yet.
- `stage-a-center-prompt-v2-sensitivity-2026-11-01.md`: frozen center-focused prompt on static/palette synthetic inputs; static artifact error corrected, palette sensitivity still failed, so treatment rejected before real media.
- `stage-a-pair-representation-2026-11-01.md`: unsupported two-image API and invalid two-frame abstention on frozen static input; one palette case unexecuted per attempt, no real-media inference.
- `stage-a-palette-probe-2026-11-01.md`: frozen one-field two-frame synthetic probe; static passed, changed palette was missed, and this representation was rejected before real-media inference.
- `stage-a-palette-composite-2026-11-01.md`: supported single-image side-by-side representation also missed the frozen palette change; no real-media inference followed.
- `stage-a-next-model-proposal-2026-11-01.md`: historical pinned Qwen3-VL acquisition proposal, superseded by the completed acquisition record.
- `stage-a-qwen3-vl-acquisition-2026-11-01.md`: owner-coded pinned 16-file Qwen3-VL acquisition, independent hashes, stale-index fallback and bounded offline load pass; no Stage A inference claim.
- `stage-a-claude-qwen-review-2026-11-01.md`: one owner-coded, tool-free Opus 5.5 cross-review; upstream content IDs and post-load artifact binding closed its strongest evidence gaps before synthetic inference.
- `stage-a-qwen-palette-pair-2026-11-01.md`: one failed trace-write attempt, localized sandbox error, and corrected Qwen two-image static/palette synthetic sensitivity pass; real semantic accuracy remains untested.

- `stage-a-qwen-center-semantic-2026-11-01.md`: first eleven-field two-image treatment rejected after noncanonical abstention on static; palette unexecuted.
- `stage-a-qwen-center-semantic-v2-2026-11-02.md`: grammar-compatible canonical abstention branches passed format checks, but Qwen abstained on both frozen synthetic inputs; no real-media inference.

- `stage-a-qwen-center-relation-2026-11-02.md`: narrow two-image center-relation question passed static, palette-only and simple drawn scene-change controls; artifact and natural-video accuracy remain untested.

- `stage-a-qwen-artifact-2026-11-02.md`: narrow artifact question passed three cartoon negative controls and an inspected artificial missing-stripe positive; real stitch artifacts remain untested.
- `stage-a-qwen-narrow-real-pilot-2026-11-02.md`: preregistered six-case provisional real pilot, deterministic two-question binder and separate human-label boundary; execution pending.

- `stage-a-qwen-rotation-control-2026-11-02.md`: identical four-landmark tiles in cyclic view order elicited false `changed` from the rejected narrow relation prompt.

- `stage-a-qwen-crossview-relation-2026-11-02.md`: explicit cross-view landmark matching passed four synthetic controls, including the prior view-order failure; fresh real holdout remains untested.

- `stage-a-crossview-holdout-2026-11-02.md`: six new source-diverse sampled-frame cases, 36-image audit, local provisional all-negative review and prepared unsent Grok manifest.
- `stage-a-qwen-crossview-real-pilot-2026-11-02.md`: offline Qwen matched all six local provisional no-change cases with 12/12 byte-identical serial repeats; no real positives or independent labels.
- `stage-a-crossview-independent-review-2026-11-02.md`: Grok corroborated six negative centers; Claude corroborated five and abstained on a possible motocross overtake; positives remain untested.
- `stage-a-qwen-crossview-exposed-story-2026-11-02.md`: the frozen cross-view Qwen prompt detected one previously labeled real story positive, a development diagnostic only.
- `stage-a-qwen-crossview-exposed-artifact-2026-11-02.md`: the known Skiing artifact is already damaged before its center and cannot test the frozen introduced-damage question.
- `stage-a-qwen-artifact-presence-2026-11-02.md`: a separately frozen presence question passed four synthetic, one exposed real positive and six exposed real-negative arms; fresh positive evidence remains absent.
- `stage-a-fresh-positive-search-2026-11-02.md`: predeclared 2-fps scan of eligible Skiing and two supplemental 360 sources yielded nine reviewed centers, six negatives and three unassessable title fades; no fresh positive or Qwen inference.
- `stage-a-skraltica-positive-search-2026-11-06.md`: licensed 2:1 ERP source validated and scanned with a frozen rotation-tolerant histogram rank; five reviewed centers were all local negatives, so no Grok or Qwen inference followed.
- `stage-a-lcs15-event-search-2026-11-06.md`: licensed 2:1 ERP launch source, whole-span contact review, one frozen provisional hull-motion positive; independent Grok review waits for Cursor CLI login.

- `stage-a-rs25-fresh-positive-2026-11-06.md`: a fresh camera cut within the same engine-test activity; the unchanged Qwen `same` result does not test semantic-positive recall.
- `stage-a-goes-fresh-semantic-positive-2026-11-08.md`: two fresh GOES-S place/activity changes independently supported by Grok and detected twice each by the offline Qwen relation prompt; source-diverse acceptance remains open.

- `stage-a-label-consistency-2026-11-09.md`: one Claude methods and five Grok visual reviews; preserves two GOES-S positives, removes unsupported RS-25 correctness claim, and rejects a context-substitution label.

- `stage-a-two-source-holdout-2026-11-09.md`: five independently labeled NBL/Anitkabir pairs, 20 valid calls, one repeated relation mismatch and a blind Claude site-versus-room ambiguity review; product granularity decision required.

## Required experiment record

Every run records question, decision unlocked, commit, configuration, hardware,
OS, FFmpeg, model/weights/checksum, input/hash, procedure, metrics, acceptance
criteria fixed before results, artifact locations, results, limitations,
conclusion and follow-up. Do not report a performance or quality claim without
the corresponding record. Acquisition is explicit; normal experiment commands
must not download assets.

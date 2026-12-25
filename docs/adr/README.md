# Architecture decision records

ADRs record decisions that constrain the project. They explain context,
decision, and consequences; design details and experimental results belong in
their respective documentation areas.

## Status meanings

- **Accepted**: current authority until explicitly superseded.
- **Proposed**: under review and not binding.
- **Superseded**: retained for history; follow the named replacement.

## Accepted decisions

| ADR | Decision |
| --- | --- |
| [0001](0001-offline-camera-agnostic-auto-director.md) | Offline, camera-agnostic auto-director identity |
| [0002](0002-full-story-before-highlights.md) | Full Story before Highlights |
| [0003](0003-equirectangular-input-boundary.md) | Equirectangular input boundary |
| [0004](0004-poc-time-to-evidence-on-m4-air.md) | Time-to-evidence on the available M4 Air and external storage |
| [0005](0005-two-pass-bounded-memory-pipeline.md) | Two-pass, bounded-memory pipeline |
| [0006](0006-explainable-global-shot-planner.md) | Explainable global shot planner |
| [0007](0007-benchmark-and-evaluation-strategy.md) | Licensed benchmark and comparative evaluation strategy |
| [0008](0008-adapter-bound-model-backends.md) | Replaceable model backends behind adapters |
| [0009](0009-bounded-detector-edge-repair.md) | Explicit detector edge repair bounded to one source pixel |
| [0010](0010-sparse-event-semantic-planning.md) | Sparse whole-video event timeline, bounded semantic review and global planning |
| [0011](0011-fail-closed-chapter-aware-foreshadow.md) | Preserve chronology unless a complete chapter map authorizes one bounded foreshadow |
| [0012](0012-visible-state-observer-semantics.md) | Visible-state observer definitions with decision-level regression review |

Create a new ADR when changing an accepted decision. Do not rewrite history to
make an old decision appear never to have existed.

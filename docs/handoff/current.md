# Current handoff

Updated: 2026-11-06T21:00:00+08:00
Repository: aegis-360
Branch: main
Baseline commit: 9f93c4a8c3371cdb9a79a58275a759e6f21b6b8c
Remote status: baseline `main` push passed exact-SHA GitHub `validate` CI (run 41245055592); newer Stage A commits are local only.
Working tree at checkpoint: LCS-15 event search and this checkpoint pending local commit; verify status.

## Objective

Build an offline 360 video auto-director. Current Stage A work tests whether
local Qwen3-VL 4B center-relation and artifact-presence questions generalize
to independently labeled real positive and negative centers. Stage B is gated.

## Last completed milestone

The frozen cross-view relation question passed four synthetic controls and
matched six provisional real no-change centers in two serial offline runs.
Grok 4.7 High reviewed all 36 frozen PNGs and corroborated six negatives;
Claude Opus 5.5 1M corroborated five and abstained on a possible motocross
overtake. The disputed case is not consensus. The relation prompt detected
one exposed Old Ghost Road story positive. See the cross-view holdout, Qwen
pilot, independent review and exposed-story experiment records.

The separately frozen artifact-presence question passed four synthetic
controls, one exposed real Skiing positive and six exposed real negatives.
The old introduced-damage question could not test the known Skiing pair
because its before frame was already damaged. See the artifact-presence
and exposed-artifact records.

The latest predeclared fresh-positive scan covered eligible unexposed Skiing
regions and two supplemental licensed 360 sources, Gaudeamus and Hundra.
It ranked three centers per source by low-resolution adjacent luma change
and rendered 36 cardinal PNGs. Source and snapshot hashes, mode and shape
were audited. Local review found six continuous-motion negatives and three
unassessable title fades, no positive. Snapshot manifest SHA-256:
`a21d630c6001812da8a0a58f58c26c08cbe3e5c80ffaa86973b9c50d0b1b89fb`.
No Qwen or external model reviewed these nine. See
`docs/experiments/stage-a-fresh-positive-search-2026-11-02.md`.

The 2026-11-06 continuation acquired the CC BY 3.0 Škraltica 360 source
into T7, verified its hash and manually validated ERP at three times.
A frozen rotation-tolerant histogram scan selected five centers.
All 20 PNGs passed manifest audit. Local before/after review found five
no-change centers, no positive. The frozen protocol therefore made no
Cursor Grok or Qwen request. See
`docs/experiments/stage-a-skraltica-positive-search-2026-11-06.md`.

The next licensed LCS-15 source matched Commons byte count and SHA-1,
passed three-time manual ERP review, and yielded one frozen provisional
ship-launch center at 42.0 seconds from bounded whole-span and fine
contact sheets. Its four-image snapshot passed hash/mode/shape audit.
Two other predeclared event types were skipped because their exact
centers were not visually resolved. Two file-reading Cursor reviews
were stopped on out-of-scope grep and shell requests, with no verdict.
The official Cursor Python SDK required a separate API key. The
logged-in CLI's ACP interface accepted four direct image blocks in
`ask` mode with no client file or terminal capability. That route
passed two synthetic controls, a previously reviewed real negative,
and an exposed real positive. It returned `refuted` for a discrete
LCS-15 event at 42.0 seconds. Personal reinspection agrees: the
ship moves over the wider interval, but the center onset is not
isolated. The earlier provisional local positive is superseded.
All five inputs, response schemas and no-tool completions passed a
separate audit. No Qwen call has run on this center. See
`docs/experiments/stage-a-cursor-acp-direct-image-review-2026-11-06.md`.

## Repository state

- Published baseline: `BinHsu/aegis-360@9f93c4a`, exact-SHA CI green.
- Local milestones: `32dfb49` cross-view holdout, `e555023` independent
  review, `634456e` exposed positives, `ce21cad` artifact presence;
  none pushed.
- T7 stores media, weights, pixels and raw outputs. Git contains only source,
  scripts, prompts and path-free aggregate evidence.
- A local gitignored SQLite task ledger tracks ordered acceptance work.

## Verified

- Cross-view holdout: all six negative by local/Grok/Qwen; Claude agreed
  on five and abstained on one. Positive recall is unmeasured.
- Exposed story and artifact positives returned valid `changed` and `present`.
- All 11 artifact-presence arms had valid JSON, traces and metrics, with no
  resource stop. Audit SHA-256:
  `532237fc7d79662110ce1a79cdb43fa80e6a2001c79a8c57d4e10cf2aa65bd4a`.
- Fresh scan: nine reviewed centers, zero supported positives. Private
  assessment SHA-256:
  `9c7b2fa19ff84e2ca54db7b5fc71b1765e1b091664ca07e043c58b6760cf4285`.
- Škraltica scan: five locally reviewed centers, all negative; 22 frozen
  snapshot files passed hash and image audit. Manifest SHA-256:
  `2831afb665cb64ae99700511d8708f7bf2dfdc584629096d9e5563f46de8ee4d`.
- LCS-15 original: 122,876,221 bytes, Commons SHA-1 matched; four-image
  snapshot manifest SHA-256:
  `efd9154d4c1d6388108af63d7778b0b01b67da60a33d1368cd0005ac28672f3d`.
- Cursor ACP direct-image route: five of five bounded requests complete,
  no tool calls, expected synthetic and previously reviewed real controls,
  LCS-15 center `refuted`.

## Rejected

- Earlier guided SmolVLM2 Stage A candidate matched 3/6 known labels despite
  byte-identical repeats. It remains rejected.
- Earlier narrow Qwen relation prompt failed a cyclic view-order control.
- The new luma rank selected viewpoint motion and graphic fades, not fresh
  semantic or capture-artifact positives. Do not adaptively replace the nine
  centers inside this frozen search.
- LCS-15 t=42.0 is rejected as a fresh positive. The ±5-second context
  cannot establish a discrete onset in the ±0.25-second center pair.
- Agent sampled-frame agreement is not human ground truth or full video/audio
  review. Sampled RSS is not total unified-memory usage.

## Pending

Seek another predeclared fresh positive with a visually isolated
center event; the current LCS-15 center must not be used as a positive
Qwen acceptance case. Reuse the audited ACP direct-image route for
independent review of a newly frozen packet. No Claude for now.
Stage B remains gated. No remote push is authorized by the current task.

## Next commands

From the repository checkout:

```sh
python3 scripts/check_handoff.py
python3 scripts/audit_cursor_acp_direct_images.py
python3 -m py_compile scripts/run_cursor_acp_direct_images.py scripts/prepare_cursor_acp_image_controls.py scripts/prepare_cursor_acp_real_controls.py
git diff --check
cursor-agent status
```

Do not rerun any consumed Cursor request. New visual packets need
new frozen manifests and a predeclared center rule.

## External artifacts

The approved external project root is T7 `aegis-360-items`. Private
source/time keys, 36 PNGs, QA sheets and manifest are in its
`build/stage-a-fresh-positive-search-v1/` tree. Exact artifact paths
and hashes are in the experiment record. Škraltica original and derived
pixels are under T7 `media/stage-a-fresh-source-v1/` and
`build/stage-a-skraltica-positive-search-v1/`. LCS-15 original and
four-image review snapshot are under T7 `media/stage-a-lcs15-event-search-v1/`
and `build/stage-a-lcs15-event-search-v1/`. No media belongs in Git.
Direct-image ACP controls, manifests and raw results are under T7
`build/stage-a-cursor-acp-direct-images-v2/` and
`build/stage-a-cursor-acp-real-controls-v1/`.

## Active agents

No delegated agent or background job remains. The owner prefers Cursor Grok
4.7 High for future independent reviews and requested no Claude for now.

## Safety and claims

Evidence supports local negative behavior and exposed positive diagnostics,
not Stage A acceptance. Preserve the disputed motocross case and three
graphic-fade abstentions. Git history holds earlier checkpoints.

# Current handoff

Updated: 2026-11-10T05:08:28+08:00
Repository: aegis-360
Branch: main
Baseline commit: 33f478c
Remote status: latest confirmed remote baseline is `BinHsu/aegis-360@9f93c4a`, exact-SHA `validate` CI green; subsequent Stage A commits remain local.
Working tree at checkpoint: clean after this local milestone commit; verify with `git status --short`.

## Objective

Build an offline 360 auto-director. Current Stage A tests local Qwen3-VL 4B cross-view center relation and artifact presence on independently reviewed real cases. Stage B remains gated.

## Last completed milestone

The new NBL/Anitkabir holdout completed 20/20 offline invocations on five
eligible pairs with identical repeats. Relation matched 4/5 frozen labels;
artifact presence matched 5/5 negatives, with no fresh artifact positive.
Qwen returned same twice for the exterior-to-interior positive. Input hashes
and row selection were verified. A blind Claude qualitative adjudication
identifies a site-versus-room semantic ambiguity, not a proven model fault.
The frozen relation gate remains failed; no post-hoc relabeling is allowed.
See `docs/experiments/stage-a-two-source-holdout-2026-11-09.md`.


2026-11-09 consistency audit: one Claude methods review plus five Grok
no-tools image requests completed. GOES-S positives remain supported.
RS-25 relocation is ambiguous; another Grok `same` is rejected because
its center is obscured and its rationale substitutes late context.
Audit passed; see `docs/experiments/stage-a-label-consistency-2026-11-09.md`.
The ordered continuation is in local ledger `stage-a-validation-nov09`.


A predeclared new-source GOES-S search resolved the open fresh-positive question for the exact relation construct. The NASA Commons original matched reported size/SHA-1; local SHA-256 is `7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da`. Manual cardinal samples made its non-2:1 panoramic layout credible. The full bounded 184-frame proxy timeline and frozen 10-fps scene scan found only three eligible peaks: title fade 6.6, tower-to-transporter 56.0, and transporter-to-launchpad 80.9 seconds. Local labels were frozen before independent review. Grok 4.7 High via logged-in Cursor ACP direct images returned `changed` for the latter two, with no tool calls. The unchanged offline Qwen relation prompt returned strict `changed` twice on both six-row packets, with identical repeat bytes, valid traces and metrics, no skipped invocations. `python3 scripts/audit_stage_a_two_source_qwen.py
python3 scripts/audit_stage_a_label_consistency.py
python3 scripts/audit_stage_a_goes_positive.py` passed. See `docs/experiments/stage-a-goes-fresh-semantic-positive-2026-11-08.md`.

The preceding RS-25 search found a camera cut within the same engine-test activity. Qwen returned `same` twice. The 2026-11-09 uniform-label audit finds the semantic-place definition ambiguous; neither a correct negative nor a missed positive can be scored. The earlier claim of a demonstrably correct `same` interpretation is withdrawn. Its first undersized image packet failed before semantic inference. See `docs/experiments/stage-a-rs25-fresh-positive-2026-11-06.md`.

## Repository state

- Latest remote baseline `BinHsu/aegis-360@9f93c4a` is CI green. Local Stage A milestones through this milestone commit are not pushed.
- T7 holds source videos, images, model assets, and raw outputs. Git holds source, scripts, checksums and aggregate experiment evidence.
- No Claude was used in this milestone. Cursor account `<redacted-account>` supplied the Grok ACP route. The route was selected and observed; upstream model identity is not independently attested.

## Verified

- Two fresh GOES-S semantic positives: local/Grok `changed`, Qwen `changed` in four of four operationally valid calls with byte-identical within-case repeats. Snapshot manifest SHA-256 `2fbc345e0e8ffee47eafbb4a46d9911da76f963b29d14a928e7e2e2261689a27`.
- GOES-S local assessment SHA-256 `c929bfff3d54ad36a983b08b3eb37e9bd5af6910fd4cfc1344b2900fb13f3ebe`.
- Earlier relation: four synthetic controls passed; six fresh provisional no-change centers matched twice; Grok agreed on six. Claude agreed on five and abstained on one. One exposed story positive passed.
- Earlier artifact-presence: four synthetic controls, one exposed real positive and six exposed negatives passed. Fresh artifact-positive acceptance has not run.
- RS-25 cut: two valid Qwen `same` runs; semantic label ambiguous, excluded from accuracy.

## Rejected

- Guided SmolVLM2 Stage A treatment matched 3/6 known labels and remains rejected.
- Earlier narrow Qwen relation prompt failed cyclic view order; current cross-view prompt supersedes it.
- LCS-15 t=42.0 provisional discrete launch positive was refuted by no-tools Grok and personal review.
- RS-25 t=97.2 cannot establish a Qwen hit or miss without a consistent semantic-place label.

## Pending

Owner decision: define the relation target at visual scene (exterior/interior)
or broader visit/activity granularity. Recommended: different visual scenes
can remain one story chapter. Freeze an explicit rubric and new prompt only
after this product decision; current results become development evidence.
No further model tuning should proceed with the ambiguous target. Stage B
remains gated. No remote publication is authorized.

## Next commands

From the repository root:

```sh
python3 scripts/audit_stage_a_two_source_qwen.py
python3 scripts/audit_stage_a_label_consistency.py
python3 scripts/audit_stage_a_goes_positive.py
python3 scripts/audit_stage_a_rs25_positive.py
python3 scripts/check_handoff.py
python3 -m py_compile scripts/*stage_a*goes*.py scripts/*stage_a*rs25*.py
git diff --check
git status --short
```

Do not rerun consumed Grok or Qwen requests; outputs are one-shot. Two-source execution is complete; the next action depends on the semantic granularity decision above.

## External artifacts

Approved external artifact root is configured as `AEGIS_DATA_DIR` on T7. GOES-S original: `media/stage-a-goes-fresh-semantic-v1/`; search, labels, image manifest and Grok results: `build/stage-a-goes-fresh-semantic-v1/`; Qwen inputs: `build/stage-a-goes-qwen-input-v1/`; Qwen results: `build/stage-a-qwen-goes-positive-results-v1/`. RS-25 original and search: `media/stage-a-rs25-fresh-positive-v1/` and `build/stage-a-rs25-fresh-positive-v1/`; valid Qwen inputs/results: `build/stage-a-rs25-qwen-input-v2/` and `build/stage-a-qwen-rs25-positive-results-v2/`. Media and pixels remain outside Git.

## Active agents

No delegated agent or background job remains. The two-source batch, five Grok image reviews and one Claude visual adjudication completed. Owner prefers Cursor Grok 4.7 High as primary; Claude is authorized for harder reviews or approximately one Claude call per five Cursor calls.

## Safety and claims

This milestone closes only the fresh relation-positive diagnostic. Sampled-frame expert agreement is not human ground truth. Sampled RSS is not total unified-memory use. Two centers from one edited film cannot justify a general accuracy claim or Stage A acceptance.

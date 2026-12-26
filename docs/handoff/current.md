# Current handoff

Updated: 2026-12-26T11:05:00+08:00
Repository: aegis-360
Branch: agent/issue-2
Baseline commit: facba7f
Remote status: Draft for #2. CI unverified. Base validator rejects detached PR checkouts. Owner team handles that fix separately.
Working tree at checkpoint: v2 generator, runner, failure binder, tests and evidence ready for draft review.

## Objective

Remove synthetic cues and near-duplicates before any v2 freeze. Original
Stage A remains unpassed. Preserve all v1 results and the six-label gate.

## Last completed milestone

The baseline includes the ten-field contract and tokenizer replay. Issue #2
adds local synthetic QA. See docs/design/stage-a-factorial-heldout-v2.md
and docs/experiments/stage-a-factorial-heldout-v2/ for evidence.

## Repository state

The v2 generator checks decoded RGB on disk. The v2 schedule runner takes
a restricted callback or captured outputs. Operational failure stops the
schedule. Semantic misses remain visible. No change to v1, CI or PR #3.

## Verified

Python 3.14.11 and Pillow 12.2.0. Stage A suite twice, 216 tests each,
three external-data skips each. All 40 pixel verifications passed. Two builds
had identical blind PNGs. Independent aligned QA matched 40/40. Initial
side-by-side review missed seven foreground labels. See visual.json.

## Rejected

PNG container equality depends on the compressor. A pixel threshold alone
misses phase shifts. A tolerance alone can hide a small vacated patch.
Do not infer natural accuracy or resolve ADR 0012 from synthetic QA.

## Pending

Verify CI on the draft head after the owner team's validator fix and repeat
external-data tests on a mounted host. Review disagreements before full
independent labeling and freeze. Native integration, sealed runtime and
owner authorization remain prerequisites for the later 80-call comparison.

## Next commands

```sh
python3.14 scripts/check_handoff.py
git diff --check origin/main...HEAD
python3.14 -m unittest discover -s tests -p 'test_stage_a_*.py'
gh run list --commit "$(git rev-parse HEAD)"
```

## External artifacts

Local ignored outputs/issue2-final/ holds synthetic PNGs. No T7 data used.
Baseline handoff at facba7f lists prior external artifacts.

## Active agents

None. Both delegated reviews have returned.

## Safety and claims

No inference, rescoring, freeze or acceptance authority. Keep runtime
isolation, provenance and resource gates in force. Never rerun v1 trials.

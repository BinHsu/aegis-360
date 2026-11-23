# Single pinned Qwen3-VL 8B candidate

## Decision and scope

After the independently blind-labeled occlusion positive still failed on 4B,
a normal Grok High Fast review completed in 83.1 seconds, no tools, supporting
ONE separately pinned 8B candidate instead of more drawing or prompt tuning.
Snapshot `.task-ledger/stage-a-next-model-review-v1/`. No substantive unresolved
conflict remains; no Claude call is needed.

Keep original observer/schema/binder, role representation, guided greedy decoding
and resource stops. This changes model weights/config, including vision depth,
width and deepstack indexes, not parameter count alone. It cannot establish a
causal size effect. First verify acquisition, then offline load, then at most the
exposed static/scene diagnostic; no repeats or multi-model sweep in this step.
A pass only keeps the candidate alive. Future fresh controls, original smoke and
twelve scored calls still remain. Milestone boundaries do not stop the owner’s
ongoing Stage A objective or authorize weakening any gate.

## Source and provenance

Conversion [model card](https://huggingface.co/lmstudio-community/Qwen3-VL-8B-Instruct-MLX-4bit)
revision `a0afc48efd9308fb14b4d58bbd49d382f7d4f845` declares Apache-2.0 and
Qwen/Qwen3-VL-8B-Instruct as base. The [upstream card](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct)
also declares Apache-2.0; current observed upstream revision is
`0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`. The conversion does NOT pin that
base revision. Do not claim derivation from the current upstream commit or
independent training-data/license provenance verification.

Pinned snapshot: 17 files, 5,776,640,252 bytes. Two safetensors shards total
5,760,665,246 bytes. Public API sizes/content IDs retained; four small config,
README and index files already verified against byte sizes and Git blob IDs.
Acquisition proposal:
`../../model-manifests/acquisition-proposals/qwen3-vl-8b-mlx-4bit-2026-11-20.json`.
Proposal SHA-256: `bc256be3e02c4825b49ef24714365b9b87a184e8f3651c8d521e3b1fd9d4d0e8`.

No executable third-party source or packages acquired. This is static weights,
configuration and tokenizer data for the existing pinned native reader, with no
trust_remote_code, pickle or install hooks. Supply-chain checks cover pinned
content, closed loader compatibility and no new execution authority; they do not
certify model behavior or training-data provenance.

## Bounds and recovery

Anonymous public HTTPS only; no private repository/media content or credentials
uploaded. Download cap 8 GiB; new model/runtime copies cap 16 GiB; no billed API
or cloud resources; deadline 1800 seconds, bounded socket reads. Separate new T7
model destination; no overwrite, automatic retry or deletion of previous models.
Per-file sizes and upstream SHA-256 (large assets) or Git blob IDs (small assets)
must match before publication. Measured SHA-256 is retained for every file.
Redirect hosts are allowlisted before following; signed URLs are not logged.

Owner explicitly clarified intent-based authorization and renewed completion of
Stage A. The engineering contract authorizes scoped acquisition needed for this
work. Per-action intent and hashes are retained in
`.task-ledger/stage-a-8b-acquisition-job-v1/intent.json`.

Five isolated downloader tests passed: verified publication, refusal to overwrite,
corrupt content, oversized transfer, manifest/source/path constraints and redirect
host/credential restrictions. Actual HTTPS smoke downloaded the pinned 2,279-byte
README to a separate T7 smoke directory and verified its source content ID.
No weight download had started at that smoke checkpoint.

## Must still work after this change

- Existing 4B weights/runtime, failed observations and all frozen labels preserved.
- Original native confinement, 120-second native wall, 8-GiB sampled RSS,
  5-GiB host-swap rise and serious/critical thermal stops retained.
- Same prompt/schema/binder and exact role/image token receipt requirements.
- No original gate call before complete prerequisites; no production integration.
- Load/forward compatibility and memory under the larger vision/head are unknown.

The scheduled download is task-owned with a durable per-file status and explicit
completion/failure. No closed-lid or session-survival claim follows solely from
a process listing. Inspect durable output before any recovery or load.

## Acquisition and runtime checkpoint

All 17 files completed in 281.222 seconds with declared source content IDs
matching. Initial launchd job exited 78 without downloads; exact inactive service
was removed, and unchanged script/manifest recovered via double-fork/setsid.
Durable progress after the launcher returned demonstrates work continued, not
closed-lid readiness. No duplicate transfer, paid service or settings change.

The index contains 750 original tensor keys pointing to four absent shards.
The first converted shard contains 1248 different keys. Existing pinned
MLXLMCommon/Load.swift explicitly falls back to conventional model*.safetensors
when index files are absent, then verifies all parameters and materializes them.
Retain the stale index unchanged; do not claim it accurately maps these weights.
Independent complete hash/header verification and bounded load remain required.
Load-only adapter built successfully; it does not decode images or infer labels.

Independent verification passed all 17 source content IDs and 1258 tensor
shapes/byte spans (1248 + 10), including no overlaps, gaps or duplicate names.
Index overlap with converted keys is zero; the documented fallback is required.
The first runtime packaging attempt correctly rejected `.gitattributes` under
the closed path contract. Its copy was preserved outside the runtime, with the
original acquisition untouched. The 16 runtime files were independently hashed
after copying, read-only and single-linked. No deletion or third model copy.
See `stage-a-qwen8b-acquisition-audit-v1.json` and
`stage-a-qwen8b-model-v1-manifest.json`.

## Bounded offline load result

Five native environment/read/model/network/write probes pass. The single
load-only call passed native teardown and postchecks in 43.357 seconds overall.
MLX peak 5,761,199,680 bytes, sampled RSS 652,886,016 bytes, host swap rose
3,874,226,176 bytes; thermal nominal. RSS is not unified memory usage.
The swap rise is below the unchanged 5-GiB stop but is material and does not
justify a no-swap or sustained-feasibility claim. No image inference occurred.
Frozen load manifest: `stage-a-qwen8b-load-freeze-v1.json`.

The next exposed static/scene pair is separately frozen in
`stage-a-qwen8b-controls-freeze-v1.json`; same role binary, prompt, schema,
binder and decoder. Exact load-result lineage required; fresh native probes
precede inference. Static first; scene only after pass; no repeats in this
bounded experiment. Any failure closes this candidate diagnostic.

## Exposed static result: rejected

All five inference-adapter native probes pass. Static completed in83.648s
overall (native telemetry60.424s), MLXpeak6,969,919,128bytes, sampledRSS
1,746,731,008bytes, hostswaprise586,091,069bytes, nominalthermal. Exact six
image/role receipts and native teardown/postchecks pass. Output status abstain
with early observed, late not_observed, relations same and nuisances absent
violates canonical abstention. Validator rejects it; scene skipped. Retained
audit reports candidate reject,1attempted1uncompleted. No original gate calls.

The first status choice has raw/masked ab51.75 versus obs44.5, bias none.
Canonicalizing other fields would still abstain and fail static; never force
observed. The original JSON schema already contains if/then, but pinned
XGrammar json_schema_converter.cc lists both as unsupported. This is an
independent constraint enforcement defect. Grok106.8s review confirms the
failure and supports model-free replay plus equivalent union compilation,
with original schema and binder retained as oracle. No Stage A passage.

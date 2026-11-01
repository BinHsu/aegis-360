# Stage A next local model proposal (2026-11-01)

**Superseded:** owner code `373` authorized the exact acquisition. All 16
files were installed and verified on T7, and a bounded offline model load
passed. See `stage-a-qwen3-vl-acquisition-2026-11-01.md` for actual results.
The following text preserves the pre-acquisition proposal and its scope.

No successor is eligible after the frozen SmolVLM2 synthetic diagnostics. A
proposed next backend is `lmstudio-community/Qwen3-VL-4B-Instruct-MLX-4bit`
at revision `552af30c9952c44f1e1a27c7c5810ded58e892bc`. The source page
and original Qwen card both display Apache-2.0. The conversion page states
4-bit MLX and 3.09 GB of weights. The already acquired `mlx-swift-lm` 3.32.3
source registers `qwen3_vl` and that exact LM Studio model ID. This is source
compatibility evidence, not a successful local load or memory benchmark.

- Conversion: <https://huggingface.co/lmstudio-community/Qwen3-VL-4B-Instruct-MLX-4bit>
- Exact revision: <https://huggingface.co/lmstudio-community/Qwen3-VL-4B-Instruct-MLX-4bit/commit/552af30c9952c44f1e1a27c7c5810ded58e892bc>
- Original model/license: <https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct>
- Local runtime evidence: `VLMModelFactory.swift` in the pinned T7
  `mlx-swift-lm-3.32.3` source, `qwen3_vl` and
  `qwen3VL4BInstruct4Bit` registrations.

The exact proposed anonymous public download has 16 files and a 4-GiB cap.
It would write only under the approved T7 model path. No repository content,
benchmark media or prompt would be sent; ordinary HTTPS request metadata
would reach the source host. There is no paid provider request. The proposal
is `../../model-manifests/acquisition-proposals/qwen3-vl-4b-mlx-4bit-2026-11-01.json`
with SHA-256 `2fd92ba8281978784b18c0f574fdef3f180f37e16cfb4ce3b4924821f00a8769`.
The target path did not exist at preparation. Before acquisition, recheck the
hash and destination. After acquisition, hash every file, check embedded
license/config and runtime load, then run the static/palette synthetic screen
offline. Real-media inference remains gated on that screen and a frozen
semantic scoring rule. No download has occurred.

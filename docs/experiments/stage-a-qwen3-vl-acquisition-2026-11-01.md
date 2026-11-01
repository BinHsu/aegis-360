# Stage A Qwen3-VL local acquisition and load (2026-11-01)

Owner code `373` was bound to the exact 16-file public acquisition proposal
SHA-256 `2fd92ba8281978784b18c0f574fdef3f180f37e16cfb4ce3b4924821f00a8769`,
source `lmstudio-community/Qwen3-VL-4B-Instruct-MLX-4bit` revision
`552af30c9952c44f1e1a27c7c5810ded58e892bc`, and the approved T7 model
destination. No private media or repository content was uploaded. The first
download stopped after eight small files because the weights redirected to
`us.aws.cdn.hf.co`, initially omitted from the downloader allowlist. Hugging
Face [documents that host as its CDN edge](https://github.com/huggingface/hub-docs/blob/main/docs/hub/models-downloading.md).
The eight completed files were rehashed; the downloader then resumed only
missing files, without overwriting them.

All 16 files completed under the 4-GiB cap: 3,109,739,508 bytes total. An
independent second pass rehashed all 16 against the acquisition record. The
weights are 3,093,767,519 bytes, SHA-256
`5dfcf44a2af6329fcca64eff81569726eb8df42e43f8d2d4818d25502f7277bd`.
The pinned README and [conversion model card](https://huggingface.co/lmstudio-community/Qwen3-VL-4B-Instruct-MLX-4bit)
claim Apache-2.0, as does the [upstream model card](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct).
The full per-file hash record remains on T7; model files are not committed.
The repository installed-asset verifier passed for this weights file and all
four preexisting installed entries.
An additional pinned-revision HEAD check matched upstream content IDs and
byte sizes for all 16 files, including SHA-256 for the weights and tokenizer
Xet files. See `stage-a-claude-qwen-review-2026-11-01.md` for the independent
review that prompted this check and its bounded result.

The pinned snapshot includes `model.safetensors.index.json`, but its 713
original shard keys name two absent shard files and have no key overlap with
the single converted `model.safetensors` (1,219 tensor entries). The pinned
`mlx-swift-lm` 3.32.3 `Load.swift` explicitly falls back to the conventional
single `model*.safetensors` file when index-named files are absent. This was
confirmed by a network-denied local model load. The first load probe failed
before model load because its adapter omitted the pinned Metal library. The
corrected v2 build used that library and passed in 6.084 seconds, with exit 0,
peak sampled RSS 995,065,856 bytes, swap rise 2,025,062,400 bytes, nominal
peak thermal and no resource stop. Sampled RSS does not measure total unified
memory, and this load does not prove image/video inference or Stage A accuracy.
The post-load audit subsequently rehashed all 16 files and matched the built
probe source, binary, Metal library and pinned loader. It is current identity
evidence, while an inference runner still needs its own immediate preflight.

Next, freeze an offline Qwen visual-temporal synthetic sensitivity treatment
before using any fresh real-media cases. The six new sampled-frame labels
remain provisional agent agreement, not owner/human ground truth. Stage B
remains closed.

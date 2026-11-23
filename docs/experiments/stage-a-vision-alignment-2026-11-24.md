# Qwen vision alignment and GELU adjudication

## Scope and observed results

Read the existing pinned native implementation and both model headers, without
loading weights or changing any inference result. All 315 vision tensors in
4B and 351 in 8B match the independently enumerated keys, shapes and BF16
dtype. Retained 4B static/scene and 8B static receipts each have six grids,
12,240 patch rows, 1,536 columns and 3,060 merged visual tokens. Five controlled
missing-key, wrong-width and token-count mutations are rejected.

The audit reads the local pinned runtime assets directly; it does not need
an agent conversation. Run `scripts/audit_stage_a_vision_alignment.py`.
The measured report is `stage-a-vision-alignment-v1.json`.

Grok 4.7 High completed an independent source/shape review in 411.3 seconds,
with no tools. It found no confirmed key, shape, patch-order, deepstack slicing,
M-RoPE or sanitation defect. These source observations are not numerical parity
or evidence that features affected the output.

## Substantive disagreement and decision

Grok proposed propagating `hidden_act=gelu_pytorch_tanh` to all four mergers if
the pinned default GELU was not tanh. The main agent checked the default:
MLXNN uses `.none`, routing to `gelu`, whose compiled body uses `erf`.
However, the reference architecture deliberately separates merger and MLP
activation. The main agent therefore opposed the proposed change.

References read without installing or executing reference code:

- [Transformers v4.57.1 Qwen3-VL implementation](https://github.com/huggingface/transformers/blob/v4.57.1/src/transformers/models/qwen3_vl/modeling_qwen3_vl.py):
  merger uses default GELU; the vision MLP reads its configured activation.
- [PyTorch GELU](https://docs.pytorch.org/docs/2.15/generated/torch.nn.GELU.html):
  the default is the Gaussian-CDF form, with tanh an explicit alternative.

Claude Opus 5.5 adjudicated only this substantive conflict in 32.7 seconds,
no tools. It rejected the proposed change: the existing Swift split matches
the reference; applying the MLP setting to the merger would introduce a
deviation. No GELU implementation was changed. This does not identify the
conversion's unknown exact base revision or prove whole-network parity.

The call used the existing first-party subscription under intent 369, a
$1.70 notional ceiling and $0 paid API/cloud usage. Observed notional cost
was $0.1271298; combined with the earlier role adjudication, $0.4026596.

## Must still work after this investigation

Original prompt/schema/binder, model assets, runtime freezes and historical
failures remain unchanged. Header and source checks grant no semantic pass.
No scene retry, model sweep or new semantic drawing is authorized by this result.

## Next bounded diagnostic

Inspect actual processor pixel values without model weights or a neural forward.
Compare frozen 960x540 rows resized to 960x544 against the pinned Pillow bicubic,
RGB rescale/normalization and patch ordering. A uniform sRGB128 calibration
fixture is numerical test data, not a new semantic control or third drawing.
Preserve all prior labels and resource bounds. Pixel parity does not establish
KV-cache, attention-mask or whole-network parity.

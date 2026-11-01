# Stage A guided field-choice trace (2026-11-01)

**Result:** the frozen `static` and `palette_step` synthetic inputs still produce the same 405-byte false-artifact observation. At the first value token of each checked field, the alternative tokens are legal, no completion/whitespace bias is active, and the model's raw scores already favor the emitted values. The immediate failure is value preference under this prompt and image sequence, not grammar exclusion. This is a synthetic diagnostic, not real-media accuracy evidence.

## Frozen object and method

The existing pinned Stage A SmolVLM2 2.2B MLX BF16 adapter, prompt, schema, six-row requests and six 960×540 images per variant were reused without modification. The diagnostic adapter was built offline from pinned local packages on T7 using `scripts/build_stage_a_choice_trace.py`; the single change to the guided loop captures the top five legal tokens at bounded field-choice positions. `scripts/run_stage_a_choice_trace.py` ran each variant once with network denied, 120-second wall, 5-GiB swap-rise, 8-GiB sampled RSS and serious/critical thermal stops. No input, weight or package was downloaded. Both diagnostic outputs matched the previous frozen output byte for byte (SHA-256 `a2ac43a0da546c1c5bf5136c3fd72ed9a0763f363cb45cfa5106759ae5a90464`). The diagnostic binary SHA-256 was `9247475088881bd7cf1cec4f9525318832ee864aad86673298b501c31f71032b`.

The trace records token index, trailing synthetic output text, top legal token IDs/fragments, raw and grammar-masked scores, and bias zone. It retains no frames, full logits or real-media request content. The two raw traces remain under T7 `build/stage-a-guided-choice-trace-v1/runs/` (static SHA-256 `1f3f8d08da9eaecabbd8b7ff86dbb029f29751f3bf583dd6c6df07366492c009`; palette SHA-256 `28571933afadb21ec515e20906630cb08a24d5a3cd2071c9cf421f9fc6ff8477`). Each contains 66 bounded points; the table below selects the first value-token point for six fields. Scores are logits, not probabilities. A multi-token enum such as `absent` is represented by its first legal token (`abs`).

| Field | Static top vs alternate raw score | Palette top vs alternate raw score | Decision at first value token |
|---|---:|---:|---|
| `activity_relation` | `same` 19.000 vs `changed` 15.312 | 19.125 vs 15.438 | `same` |
| `setting_relation` | `same` 20.250 vs `changed` 14.938 | 20.125 vs 15.062 | `same` |
| `viewpoint_change` | `present` 16.625 vs `abs` 16.375 | 16.625 vs 16.250 | `present` |
| `foreground_rearrangement` | `present` 17.875 vs `abs` 16.375 | 17.875 vs 16.375 | `present` |
| `exposure_or_palette_change` | `present` 17.875 vs `abs` 14.688 | 17.750 vs 14.750 | `present` |
| `capture_or_projection_artifact` | `present` 17.250 vs `abs` 14.438 | 17.125 vs 14.375 | `present` |

At these first value-token points, raw and grammar-masked scores are equal for the listed legal candidates, and the bias zone is `none`. The alternative complete JSON objects were previously accepted through EOS by the tokenizer/schema probe. The result localizes the repeated false-artifact value to model scoring under this prompt and sequence; it does not prove whether the weight, prompt wording, temporal representation, or a combination causes that scoring. It does not justify a threshold or an artifact-priority patch.

## Operational result and next decision

Both invocations exited 0 with no stop reason and no unexecuted cases. Static ran 22.318 s, sampled peak RSS 1,174,290,432 bytes, swap rise 2,967,134,536 bytes, peak thermal `fair`. Palette ran 18.215 s, sampled peak RSS 2,709,667,840 bytes, swap rise 0, peak thermal `fair`. These are sampled process/RSS measurements, not total unified memory or sustained throughput. The synthetic runs cannot replace a fresh labeled real-media gate.

Next, define the successor treatment based on these findings and assemble independent center-event labels from fresh video intervals outside the original six centers and their ±30-second neighborhoods. Freeze the treatment, selection and scoring before inference. Stage A and Stage B remain closed.

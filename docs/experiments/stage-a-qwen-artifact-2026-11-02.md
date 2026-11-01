# Stage A Qwen narrow artifact screen (2026-11-02)

## Frozen before inference

Use the existing pinned Qwen two-image adapter, model, closed request,
guided decoder, resource limits, network denial and T7 write confinement.
Ask a separate one-field capture/projection damage question. Prompt SHA-256
is `406620e4bcec41f946a5fda8c7da12c560b1cad90da4400294e57e6711f94a4b`;
schema SHA-256 is
`8f828cf5d8c3ae767d91fb71a3c890691b17d01ce8ebf4e8b2d65f117c0b6000`.
Allowed values are `present`, `absent`, `unclear`. Freeze a read-only prompt
tree and rehash it before every run.

Run once each in fresh result directories on the existing static,
palette-only and simple drawn scene-change controls; all expect `absent`.
Then create a separate synthetic positive from the same drawn indoor image:
three clean frames followed by three frames with a broad black missing
vertical stripe and high-contrast jagged glitch edges across all four views.
Inspect the before/after PNGs and freeze their hashes before inference. Its
expected value is `present`. This is artificial image damage, not an example
of a genuine 360 stitch failure. Strict one-field JSON, metrics and trace
are required; `unclear` fails readable controls. A failed arm rejects this
artifact treatment before the provisional real pilot. A four-arm pass
permits a frozen deterministic binder, not Stage A acceptance.

## Result

All four one-shot arms passed with valid strict JSON, traces, numeric metrics,
nominal thermal state and no resource stop. Static, palette-only and clean
scene-change returned `absent`; the visually inspected artificial missing
stripe returned `present`. Elapsed times were 14.138, 12.158, 12.142 and
12.156 s. Sampled peak RSS values were 1,136,705,536 B, 637,304,832 B,
1,380,401,152 B and 694,042,624 B. Host swap rises were 82,439,046 B,
0 B, 0 B and 147,786,302 B. All four invocations executed.

The positive input changed from SHA-256
`085b24ad2709d954f8bf7077d7061db007995e2f981e19dd10cbd4de69e54e62`
to `4c3f7e15af8fd17886cf69fac5115fee49eac14d9cc293b4ecf254d0cd0b23ca`.
The prompt manifest SHA-256 was
`f5efe7f6a2a52a21cdc94ab46f5d16e8b7a4cd75b24c73d4a2ee68073d578bee`.
T7 records are under `build/stage-a-qwen-artifact-results-v1/`.
This establishes only a cartoon image-damage discriminator. There is no
real stitch-error positive or natural-video artifact accuracy result.

Later audit: these one-field choice-trace sidecars contain zero `choices`
entries. The recorded structural sidecar check passed, but no token rankings
were measured. The JSON classifications above are unchanged.

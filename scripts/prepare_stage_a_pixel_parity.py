#!/usr/bin/env python3
"""Freeze weight-free pixel parity inputs and a pinned Pillow/stdlib reference."""
import array
import hashlib
import json
from pathlib import Path
import sys

import PIL
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
BASE = Path('/Volumes/T7/aegis-360-items/build')
ROOT = BASE / 'stage-a-pixel-parity-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reference(path):
    with Image.open(path) as image:
        rgb = image.convert('RGB').resize((960, 544), Image.Resampling.BICUBIC).tobytes()
    lookup = [(n / 255.0 - 0.5) / 0.5 for n in range(256)]
    output = array.array('f')
    # Independent explicit enumeration of (t, H-block, W-block, intra-H,
    # intra-W, channel, temporal-copy, patch-Y, patch-X), with t=1.
    for block_y in range(17):
        for block_x in range(30):
            for inner_y in range(2):
                for inner_x in range(2):
                    x = (block_x * 2 + inner_x) * 16
                    y = (block_y * 2 + inner_y) * 16
                    for channel in range(3):
                        patch = [lookup[rgb[((y+dy)*960+x+dx)*3+channel]]
                                 for dy in range(16) for dx in range(16)]
                        output.extend(patch)
                        output.extend(patch)
    if len(output) != 2040 * 1536:
        raise ValueError('reference shape mismatch')
    return output.tobytes()


def main():
    if PIL.__version__ != '12.2.0' or sys.byteorder != 'little':
        raise ValueError('reference environment changed')
    ROOT.mkdir(mode=0o700)
    (ROOT / 'native').mkdir(mode=0o700)
    gray = ROOT / 'gray128.png'
    Image.new('RGB', (960, 540), (128, 128, 128)).save(gray)
    request_path = BASE / 'stage-a-qwen-occlusion-controls-v1/runs/scene/first/request.json'
    request = json.loads(request_path.read_text())
    bundle = BASE / 'stage-a-qwen-occlusion-controls-v1/scene/bundle'
    inputs = [bundle / row['path'] for row in request['media']] + [gray]
    original = json.loads((BASE / 'stage-a-qwen-occlusion-controls-v1/manifest.json').read_text())
    expected = next(x for x in original['cases'] if x['case'] == 'scene')['image_sha256s']
    if [sha(path) for path in inputs[:6]] != expected:
        raise ValueError('frozen source images changed')
    config4 = BASE / 'stage-a-qwen-model-runtime-v1/preprocessor_config.json'
    config8 = BASE / 'stage-a-qwen8b-model-runtime-v1/preprocessor_config.json'
    if json.loads(config4.read_text()) != json.loads(config8.read_text()):
        raise ValueError('processor configs differ')
    rows = []
    for index, path in enumerate(inputs, 1):
        source_hash = sha(path)
        target = ROOT / f'reference-{source_hash[:16]}.f32'
        if not target.exists():
            target.write_bytes(reference(path))
        rows.append({'index': index, 'source_sha256': source_hash,
                     'reference_file': target.name, 'reference_sha256': sha(target),
                     'calibration': index == 7})
    spec = {'request_path': str(request_path), 'bundle_root': str(bundle),
            'gray_path': str(gray), 'output_root': str(ROOT / 'native')}
    (ROOT / 'spec.json').write_text(json.dumps(spec, sort_keys=True) + '\n')
    manifest = {'rows': rows, 'pillow_version': PIL.__version__, 'shape_per_image': [2040, 1536],
                'grid_per_image': [1, 34, 60], 'request_sha256': sha(request_path),
                'spec_sha256': sha(ROOT / 'spec.json'), 'processor_config_sha256': sha(config4),
                'criteria': {'gray_expected': (128/255-.5)/.5, 'gray_max_abs_error': 0.01,
                             'frame_mean_abs_error': 0.005, 'frame_p99_abs_error': 0.03},
                'limits': 'Pixel-parity criteria only; not a model-accuracy guarantee. No weights or neural forward.',
                'source_sha256': {str(p.relative_to(REPO)): sha(p) for p in [
                    REPO / 'scripts/prepare_stage_a_pixel_parity.py',
                    REPO / 'tools/stage_a_vlm/StageAPixelParityMain.swift']}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'state': 'prepared', 'rows': len(rows), 'manifest_sha256': sha(ROOT / 'manifest.json')}))


if __name__ == '__main__':
    main()

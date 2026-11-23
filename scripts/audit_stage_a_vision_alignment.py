#!/usr/bin/env python3
"""Check pinned vision header shapes and retained grid arithmetic, not neural values."""
import hashlib
import json
from pathlib import Path
import struct
import copy

REPO = Path(__file__).resolve().parents[1]


def check_vision(config, tensors):
    v = config['vision_config']
    h, middle, out = v['hidden_size'], v['intermediate_size'], v['out_hidden_size']
    merge = v['spatial_merge_size']
    joined = h * merge * merge
    indexes = v['deepstack_visual_indexes']
    if indexes != sorted(set(indexes)) or any(i < 0 or i >= v['depth'] for i in indexes):
        raise ValueError('deepstack indexes invalid')
    if out != config['text_config']['hidden_size']:
        raise ValueError('vision/language width mismatch')
    expected = {}

    def put(name, shape):
        expected['vision_tower.' + name] = {'shape': shape, 'dtype': 'BF16'}

    def affine(name, rows, cols):
        put(name + '.weight', [rows, cols])
        put(name + '.bias', [rows])

    def norm(name, width):
        put(name + '.weight', [width])
        put(name + '.bias', [width])

    put('patch_embed.proj.weight', [h, v['temporal_patch_size'], v['patch_size'], v['patch_size'], v['in_channels']])
    put('patch_embed.proj.bias', [h])
    put('pos_embed.weight', [v['num_position_embeddings'], h])
    for i in range(v['depth']):
        prefix = f'blocks.{i}.'
        affine(prefix + 'attn.qkv', 3*h, h)
        affine(prefix + 'attn.proj', h, h)
        affine(prefix + 'mlp.linear_fc1', middle, h)
        affine(prefix + 'mlp.linear_fc2', h, middle)
        norm(prefix + 'norm1', h)
        norm(prefix + 'norm2', h)
    for name, width in [('merger', h)] + [(f'deepstack_merger_list.{i}', joined) for i in range(len(indexes))]:
        affine(name + '.linear_fc1', joined, joined)
        affine(name + '.linear_fc2', out, joined)
        norm(name + '.norm', width)
    if tensors != expected:
        missing = sorted(set(expected) - set(tensors))
        extra = sorted(set(tensors) - set(expected))
        wrong = sorted(k for k in expected.keys() & tensors.keys() if tensors[k] != expected[k])
        raise ValueError(f'vision header mismatch: missing={missing}, extra={extra}, wrong={wrong}')
    return {'vision_tensors_checked': len(expected), 'vision_blocks': v['depth'],
            'deepstack_vision_indexes': indexes, 'language_insertion_layers_in_source': list(range(len(indexes))),
            'vision_width': h, 'language_width': out, 'all_vision_dtype': 'BF16'}


def check_receipt(config, receipt):
    v = config['vision_config']
    grids = receipt['image_grids_thw']
    patches = [t*h*w for t, h, w in grids]
    merge_area = v['spatial_merge_size'] ** 2
    tokens = [p // merge_area for p in patches]
    columns = v['in_channels'] * v['temporal_patch_size'] * v['patch_size'] ** 2
    if (len(grids) != receipt['image_count'] or any(p % merge_area for p in patches)
            or receipt['pixel_tensor_shape'] != [sum(patches), columns]
            or receipt['per_image_visual_tokens'] != tokens
            or receipt['visual_token_count'] != sum(tokens)):
        raise ValueError('patch/visual-token receipt mismatch')
    return {'images': len(grids), 'patch_rows': sum(patches), 'patch_columns': columns,
            'merged_visual_tokens': sum(tokens), 'source_only_deepstack_expected_rows': sum(tokens)}


def main():
    base = Path('/Volumes/T7/aegis-360-items/build')
    data = {}
    for name, directory in [('4b', 'stage-a-qwen-model-runtime-v1'), ('8b', 'stage-a-qwen8b-model-runtime-v1')]:
        model = base / directory
        headers = {}
        for path in sorted(model.glob('*.safetensors')):
            with path.open('rb') as stream:
                length = struct.unpack('<Q', stream.read(8))[0]
                if not 0 < length < 16*1024*1024:
                    raise ValueError('invalid tensor header length')
                header = json.loads(stream.read(length))
            for key, value in header.items():
                if key == '__metadata__':
                    continue
                if key in headers:
                    raise ValueError('duplicate tensor key')
                headers[key] = {'dtype': value['dtype'], 'shape': value['shape']}
        vision = {k: v for k, v in headers.items() if k.startswith('vision_tower.')}
        data[name] = {'config': json.loads((model/'config.json').read_text()),
                      'preprocessor': json.loads((model/'preprocessor_config.json').read_text()),
                      'vision_tensors': vision, 'total_tensors': len(headers), 'vision_tensor_count': len(vision),
                      'language_embed': {k: v for k, v in headers.items() if 'embed_tokens' in k or 'lm_head' in k}}
    for name, relative in [('4b_static', 'stage-a-qwen-occlusion-controls-v1/runs/static/first'),
                           ('4b_scene', 'stage-a-qwen-occlusion-controls-v1/runs/scene/first'),
                           ('8b_static', 'stage-a-qwen8b-controls-v1/runs/static/first')]:
        data[name] = json.loads((base / relative / 'scratch/input-receipt.json').read_text())
    models = {name: check_vision(data[name]['config'], data[name]['vision_tensors']) for name in ('4b', '8b')}
    receipts = {name: check_receipt(data[name[:2]]['config'], data[name]) for name in ('4b_static', '4b_scene', '8b_static')}
    mutations = []
    for name in ('4b', '8b'):
        for kind in ('missing_deepstack', 'wrong_merger_width'):
            changed = copy.deepcopy(data[name]['vision_tensors'])
            if kind == 'missing_deepstack':
                del changed['vision_tower.deepstack_merger_list.0.norm.weight']
            else:
                changed['vision_tower.merger.linear_fc2.weight']['shape'][0] += 1
            try:
                check_vision(data[name]['config'], changed)
            except ValueError as error:
                if 'vision header mismatch' not in str(error):
                    raise
            else:
                raise ValueError('header mutation was not detected')
            mutations.append(name + '/' + kind)
    changed = copy.deepcopy(data['8b_static'])
    changed['visual_token_count'] -= 1
    try:
        check_receipt(data['8b']['config'], changed)
    except ValueError as error:
        if 'receipt mismatch' not in str(error):
            raise
    else:
        raise ValueError('receipt mutation was not detected')
    mutations.append('8b/visual_token_count')
    report = {'state': 'pass', 'models': models, 'receipts': receipts,
              'controlled_mutations_rejected': mutations,
              'snapshot_sha256': hashlib.sha256(json.dumps(data, indent=2, sort_keys=True).encode()).hexdigest(),
              'limitations': 'Stored header and retained receipt arithmetic only; no pixel values, deepstack activation, numeric parity or semantic accuracy measured.'}
    (REPO / 'docs/experiments/stage-a-vision-alignment-v1.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()

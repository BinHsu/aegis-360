#!/usr/bin/env python3
"""Measure whether retained image differences survive the Qwen pixel processor.

Weight-free. The diagnostic adapter does not resize pixels itself: it calls
container.prepare, which uses the patched Qwen3VLProcessor. This script repeats
the pinned Pillow enumeration of that processor (the reference pixel-parity v2
matched) and diffs the resulting patch tensors. It never loads model weights.
"""
import array
import hashlib
import json
import math
from pathlib import Path

import PIL
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
DATA = Path('/Volumes/T7/aegis-360-items/build')
STAGE = DATA / 'stage-a-qwen8b-visible-state-diagnostic-v3'
CONFIG = DATA / 'stage-a-qwen8b-model-runtime-v1/preprocessor_config.json'
PINNED_REFERENCE = DATA / 'stage-a-pixel-parity-v1/reference-e001ed01ad9b1df5.f32'
NATIVE_V2 = DATA / 'stage-a-pixel-parity-v2/native/row-01.f32'
NATIVE_MANIFEST = DATA / 'stage-a-pixel-parity-v2/manifest.json'
RESULT = Path('/private/tmp/claude-501/s/440408825051/scratchpad/1103-image-path-tensor-result.json')

SOURCE_W = 960
SOURCE_H = 540
SHIFT_X = 48
# Opaque figure/desk bounds in one 480x270 tile, exclusive end.
# Head starts at y=35, desk spans x=75..405, feet end at y=256.
FIGURE_BOX = (75, 35, 406, 257)
STRICT = 1e-6
CODE = 1 / 255
CLEAR_RECALL = 0.5
CLEAR_MAX_ABS = 0.25
CLEAR_MIN_XSPAN = 3

CITATIONS = {
    'adapter_prepare': 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift:84',
    'adapter_receipt_grid': 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift:109-112',
    'adapter_package': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-repaired-adapter-v1/Package.swift:4',
    'pillow_bicubic': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/Qwen3VL.swift:22-31',
    'vision_token_budget': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/Qwen3VL.swift:54-59',
    'target_size_call': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/Qwen3VL.swift:80-89',
    'resample_normalize_patchify': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/Qwen3VL.swift:101-120',
    'pixel_budget_fields': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/Qwen3VL.swift:273-278',
    'target_size': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/QwenVL.swift:162-211',
    'patchify': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/Models/QwenVL.swift:251-294',
    'srgb_tone_curve': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/MediaProcessing.swift:55-59',
    'normalize': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXVLM/MediaProcessing.swift:140-161',
    'pillow_enumeration': 'scripts/prepare_stage_a_pixel_parity.py:21-41',
    'shift_dx': 'scripts/prepare_stage_a_foreground_factorial.py:31',
    'figure_draw': 'scripts/prepare_stage_a_qwen_occlusion_controls.py:23-35',
    'preprocessor_config': str(CONFIG),
}


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def round_half_away(value):
    if value >= 0:
        return int(math.floor(value + 0.5))
    return int(math.ceil(value - 0.5))


def target_size(height, width, factor, min_pixels, max_pixels):
    """QwenVL.targetSize. Returns (height, width, branch)."""
    if height < factor or width < factor:
        raise ValueError('image smaller than the patch factor')
    if max(height, width) / min(height, width) > 200:
        raise ValueError('aspect ratio above 200')
    h_bar = max(factor, round_half_away(height / factor) * factor)
    w_bar = max(factor, round_half_away(width / factor) * factor)
    branch = 'factor_round'
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = math.floor(height / beta / factor) * factor
        w_bar = math.floor(width / beta / factor) * factor
        branch = 'max_pixels'
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / factor) * factor
        w_bar = math.ceil(width * beta / factor) * factor
        branch = 'min_pixels'
    h_bar = (h_bar // factor) * factor
    w_bar = (w_bar // factor) * factor
    if h_bar <= 0 or w_bar <= 0:
        raise ValueError('invalid target size')
    return h_bar, w_bar, branch


def processor_spec(config, source_w=SOURCE_W, source_h=SOURCE_H):
    patch = int(config['patch_size'])
    merge = int(config['merge_size'])
    temporal = int(config['temporal_patch_size'])
    mean = config['image_mean']
    std = config['image_std']
    if patch <= 0 or merge <= 0 or temporal != 2:
        raise ValueError('unexpected patch, merge, or temporal size')
    if mean != [0.5, 0.5, 0.5] or std != [0.5, 0.5, 0.5]:
        raise ValueError('unexpected normalization')
    if int(config['resample']) != int(Image.Resampling.BICUBIC):
        raise ValueError('resample is not Pillow bicubic')
    factor = patch * merge
    ceiling = int(config['size']['longest_edge'])
    floor = int(config['size']['shortest_edge'])
    effective_max = min(ceiling, factor * factor * 1280)
    resized_h, resized_w, branch = target_size(
        source_h, source_w, factor, floor, effective_max)
    if resized_h % patch or resized_w % patch:
        raise ValueError('resize is not a whole number of patches')
    grid_h = resized_h // patch
    grid_w = resized_w // patch
    if grid_h % merge or grid_w % merge:
        raise ValueError('grid is not divisible by the merge size')
    scale_x = resized_w / source_w
    scale_y = resized_h / source_h
    return {
        'patch_size': patch,
        'merge_size': merge,
        'temporal_patch_size': temporal,
        'factor': factor,
        'min_pixels': floor,
        'max_pixels_config': ceiling,
        'max_pixels_effective': effective_max,
        'resize_branch': branch,
        'source_w': source_w,
        'source_h': source_h,
        'resized_w': resized_w,
        'resized_h': resized_h,
        'scale_x': scale_x,
        'scale_y': scale_y,
        'shift_source_px': SHIFT_X,
        'shift_processed_px': SHIFT_X * scale_x,
        'shift_patches': (SHIFT_X * scale_x) / patch,
        'grid_thw': [1, grid_h, grid_w],
        'patches': grid_h * grid_w,
        'patch_length': 3 * temporal * patch * patch,
        'grid_h': grid_h,
        'grid_w': grid_w,
        'half_h': grid_h // 2,
        'half_w': grid_w // 2,
        'lookup': [(n / 255.0 - 0.5) / 0.5 for n in range(256)],
    }


def process_image(image, spec):
    """Pinned enumeration: bicubic resize, (u8/255-0.5)/0.5, temporal copy, patch order."""
    rgb = image.convert('RGB').resize(
        (spec['resized_w'], spec['resized_h']), Image.Resampling.BICUBIC).tobytes()
    lookup = spec['lookup']
    width = spec['resized_w']
    patch = spec['patch_size']
    merge = spec['merge_size']
    output = array.array('f')
    for block_y in range(spec['grid_h'] // merge):
        for block_x in range(spec['grid_w'] // merge):
            for inner_y in range(merge):
                for inner_x in range(merge):
                    x0 = (block_x * merge + inner_x) * patch
                    y0 = (block_y * merge + inner_y) * patch
                    for channel in range(3):
                        values = [lookup[rgb[((y0 + dy) * width + x0 + dx) * 3 + channel]]
                                  for dy in range(patch) for dx in range(patch)]
                        output.extend(values)
                        output.extend(values)
    expected = spec['patches'] * spec['patch_length']
    if len(output) != expected:
        raise ValueError('tensor shape mismatch')
    return output


def diff_metrics(left, right, patch_length, thresholds):
    count = len(left)
    if count != len(right) or patch_length <= 0 or count % patch_length:
        raise ValueError('tensor lengths do not match the patch size')
    patches = count // patch_length
    sum_abs = 0.0
    sum_sq = 0.0
    max_abs = 0.0
    names = list(thresholds)
    changed = {name: [] for name in names}
    for patch_index in range(patches):
        base = patch_index * patch_length
        local = 0.0
        for offset in range(patch_length):
            delta = left[base + offset] - right[base + offset]
            if delta < 0:
                delta = -delta
            sum_abs += delta
            sum_sq += delta * delta
            if delta > local:
                local = delta
        if local > max_abs:
            max_abs = local
        for name in names:
            if local > thresholds[name]:
                changed[name].append(patch_index)
    return {
        'values': count,
        'l1_mean': sum_abs / count,
        'l2': math.sqrt(sum_sq),
        'l2_rms': math.sqrt(sum_sq / count),
        'max_abs': max_abs,
        'changed_patch_index': changed,
        'patch_count': patches,
    }


def cell(index, spec):
    merge = spec['merge_size']
    blocks_x = spec['grid_w'] // merge
    inner_count = merge * merge
    block = index // inner_count
    inner = index % inner_count
    block_y, block_x = divmod(block, blocks_x)
    inner_y, inner_x = divmod(inner, merge)
    return block_y * merge + inner_y, block_x * merge + inner_x


def quadrant_name(row, col, spec):
    vertical = 'top' if row < spec['half_h'] else 'bottom'
    horizontal = 'left' if col < spec['half_w'] else 'right'
    return vertical + '_' + horizontal


def figure_union_contains(x, y):
    tile_x = 0 if x < 480 else 480
    tile_y = 0 if y < 270 else 270
    local_x = x - tile_x
    local_y = y - tile_y
    x0, y0, x1, y1 = FIGURE_BOX
    return x0 <= local_x < (x1 + SHIFT_X) and y0 <= local_y < y1


def summarize_cells(indices, spec):
    cells = [cell(index, spec) for index in indices]
    groups = {name: [] for name in (
        'top_left', 'top_right', 'bottom_left', 'bottom_right')}
    in_figure = 0
    for row, col in cells:
        groups[quadrant_name(row, col, spec)].append([row, col])
        center_x = (col + 0.5) * spec['patch_size'] / spec['scale_x']
        center_y = (row + 0.5) * spec['patch_size'] / spec['scale_y']
        if figure_union_contains(center_x, center_y):
            in_figure += 1
    quadrants = {}
    spans = []
    for name, members in groups.items():
        rows = sorted({item[0] for item in members})
        cols = sorted({item[1] for item in members})
        span = (cols[-1] - cols[0] + 1) if cols else 0
        spans.append(span)
        tile = spec['half_h'] * spec['half_w']
        quadrants[name] = {
            'changed_patches': len(members),
            'fraction': len(members) / tile,
            'rows': rows,
            'cols': cols,
            'x_span': span,
            'cells': members,
        }
    return {
        'cells': cells,
        'rows': sorted({item[0] for item in cells}),
        'cols': sorted({item[1] for item in cells}),
        'quadrants': quadrants,
        'quadrants_with_change': sum(1 for span in spans if span),
        'min_quadrant_x_span': min(spans) if spans else 0,
        'figure_union_patch_centers': in_figure,
    }


def verdict(changed_cells, raw_cells, max_abs, quadrant_count, x_span):
    if max_abs <= CODE or not changed_cells:
        return 'vanishes'
    if not raw_cells:
        return 'vanishes'
    recall = len(set(changed_cells) & set(raw_cells)) / len(set(raw_cells))
    if (recall >= CLEAR_RECALL and max_abs >= CLEAR_MAX_ABS
            and quadrant_count == 4 and x_span >= CLEAR_MIN_XSPAN):
        return 'survives clearly'
    return 'blurred'


def raw_pair(left, right, spec):
    if left.size != (SOURCE_W, SOURCE_H) or right.size != (SOURCE_W, SOURCE_H):
        raise ValueError('raw image is not 960x540')
    a = left.convert('RGB').tobytes()
    b = right.convert('RGB').tobytes()
    if len(a) != len(b):
        raise ValueError('raw byte lengths differ')
    sum_abs = 0.0
    sum_sq = 0.0
    max_abs = 0
    changed_pixels = 0
    boxes = {name: None for name in (
        'top_left', 'top_right', 'bottom_left', 'bottom_right')}
    quadrant_pixels = {name: 0 for name in boxes}
    projected = set()
    width = SOURCE_W
    for index in range(SOURCE_W * SOURCE_H):
        base = index * 3
        pixel_max = 0
        for channel in range(3):
            gap = a[base + channel] - b[base + channel]
            if gap < 0:
                gap = -gap
            sum_abs += gap
            sum_sq += gap * gap
            if gap > pixel_max:
                pixel_max = gap
        if pixel_max > max_abs:
            max_abs = pixel_max
        if pixel_max == 0:
            continue
        changed_pixels += 1
        y, x = divmod(index, width)
        name = ('top' if y < 270 else 'bottom') + '_' + ('left' if x < 480 else 'right')
        quadrant_pixels[name] += 1
        box = boxes[name]
        local_x = x % 480
        local_y = y % 270
        if box is None:
            boxes[name] = [local_x, local_y, local_x, local_y]
        else:
            box[0] = min(box[0], local_x)
            box[1] = min(box[1], local_y)
            box[2] = max(box[2], local_x)
            box[3] = max(box[3], local_y)
        proc_x = (x + 0.5) * spec['scale_x']
        proc_y = (y + 0.5) * spec['scale_y']
        col = min(spec['grid_w'] - 1, int(proc_x / spec['patch_size']))
        row = min(spec['grid_h'] - 1, int(proc_y / spec['patch_size']))
        projected.add((row, col))
    values = len(a)
    scale = 127.5
    return {
        'uint8': {
            'l1_mean': sum_abs / values,
            'l2': math.sqrt(sum_sq),
            'l2_rms': math.sqrt(sum_sq / values),
            'max_abs': max_abs,
            'changed_pixels': changed_pixels,
            'changed_pixel_fraction': changed_pixels / (SOURCE_W * SOURCE_H),
        },
        'normalized': {
            'l1_mean': (sum_abs / values) / scale,
            'l2': math.sqrt(sum_sq) / scale,
            'l2_rms': math.sqrt(sum_sq / values) / scale,
            'max_abs': max_abs / scale,
            'note': 'One uint8 step is 1/127.5 after (u8/255-0.5)/0.5, which is already above both 1e-6 and 1/255.',
        },
        'quadrant_changed_pixels': quadrant_pixels,
        'quadrant_local_bbox': boxes,
        'projected_patch_cells': sorted(projected),
    }


def round_metric(value):
    if isinstance(value, float):
        return round(value, 8)
    return value


def public_metrics(metrics, spec):
    located = {}
    counts = {}
    for name, indices in metrics['changed_patch_index'].items():
        summary = summarize_cells(indices, spec)
        counts[name] = {
            'changed_patches': len(indices),
            'fraction': len(indices) / metrics['patch_count'],
            'rows': summary['rows'],
            'cols': summary['cols'],
            'quadrants_with_change': summary['quadrants_with_change'],
            'min_quadrant_x_span': summary['min_quadrant_x_span'],
            'figure_union_patch_centers': summary['figure_union_patch_centers'],
        }
        located[name] = summary['quadrants']
    return {
        'shape': [metrics['patch_count'], spec['patch_length']],
        'grid_thw': spec['grid_thw'],
        'l1_mean': round_metric(metrics['l1_mean']),
        'l2': round_metric(metrics['l2']),
        'l2_rms': round_metric(metrics['l2_rms']),
        'max_abs': round_metric(metrics['max_abs']),
        'thresholds': {'strict': STRICT, 'one_over_255': CODE},
        'counts': counts,
        'quadrants_one_over_255': located['one_over_255'],
    }


def load_row(case, kind, name):
    if kind == 'raw':
        path = STAGE / case / 'raw' / name
    else:
        matches = sorted((STAGE / case / 'bundle' / 'media').glob('*/' + name))
        if len(matches) != 1:
            raise ValueError('expected one model-visible ' + name + ' for ' + case)
        path = matches[0]
    if not path.is_file():
        raise ValueError('missing ' + str(path))
    return path


def tensor_for(path, spec, cache):
    digest = sha256_file(path)
    if digest not in cache:
        with Image.open(path) as image:
            cache[digest] = process_image(image, spec)
    return digest, cache[digest]


def mean_abs_against(tensor, path):
    reference = array.array('f')
    reference.frombytes(path.read_bytes())
    if len(reference) != len(tensor):
        raise ValueError('calibration tensor length mismatch')
    total = 0.0
    worst = 0.0
    for got, expected in zip(tensor, reference):
        gap = got - expected
        if gap < 0:
            gap = -gap
        total += gap
        if gap > worst:
            worst = gap
    return {'values': len(tensor), 'l1_mean': total / len(tensor), 'max_abs': worst,
            'byte_identical': tensor.tobytes() == path.read_bytes()}


def measure():
    config = json.loads(CONFIG.read_text())
    spec = processor_spec(config)
    if spec['resize_branch'] != 'factor_round':
        raise ValueError('960x540 unexpectedly left the factor-round branch')
    if spec['resized_w'] != 960 or spec['resized_h'] != 544:
        raise ValueError('resize target is not 960x544')
    if spec['grid_thw'] != [1, 34, 60] or spec['patch_length'] != 1536:
        raise ValueError('grid or patch width drifted from the diagnostic receipt')
    rows = {}
    for case in ('A', 'B', 'C', 'D'):
        rows[case] = {}
        for name in ('row-01.png', 'row-04.png'):
            for kind in ('bundle', 'raw'):
                path = load_row(case, kind, name)
                rows[case].setdefault(name, {})[kind] = {
                    'path': str(path), 'sha256': sha256_file(path),
                }
        listed = sorted(item.name for item in (STAGE / case / 'raw').glob('row-*.png'))
        rows[case]['raw_sha256'] = {name: sha256_file(STAGE / case / 'raw' / name) for name in listed}
    receipts = {}
    for case in ('A', 'B', 'C', 'D'):
        receipt = json.loads((STAGE / 'runs' / case / 'once' / 'scratch' / 'input-receipt.json').read_text())
        receipts[case] = {
            'image_grids_thw': receipt['image_grids_thw'],
            'pixel_tensor_shape': receipt['pixel_tensor_shape'],
            'image_sha256s': receipt['image_sha256s'],
        }
        if receipt['image_grids_thw'] != [[1, 34, 60]] * 6:
            raise ValueError(case + ' receipt grid is not 1x34x60')
        if receipt['pixel_tensor_shape'] != [12240, 1536]:
            raise ValueError(case + ' receipt tensor is not 12240x1536')
        hashes = receipt['image_sha256s']
        early = rows[case]['row-01.png']['bundle']['sha256']
        late = rows[case]['row-04.png']['bundle']['sha256']
        if hashes[0] != early or hashes[3] != late:
            raise ValueError(case + ' bundle row is not the image named by the receipt')
        if hashes[:3] != [early, early, early] or hashes[3:] != [late, late, late]:
            raise ValueError(case + ' packet is not three copies of early and three of late')
    cache = {}
    pairs = {}
    for label, left_case, right_case in (
            ('D_vs_A', 'D', 'A'), ('B_vs_C', 'B', 'C')):
        pairs[label] = pair_report(left_case, right_case, rows, spec, cache)
    early = rows['A']['row-01.png']['bundle']['sha256']
    shared_early = {
        case: rows[case]['row-01.png']['bundle']['sha256'] == early
        for case in ('A', 'B', 'C', 'D')
    }
    calibration = {'pinned_pillow_reference': None, 'native_v2_row01': None}
    early_path = Path(rows['A']['row-01.png']['bundle']['path'])
    digest, tensor = tensor_for(early_path, spec, cache)
    if PINNED_REFERENCE.is_file() and digest.startswith('e001ed01ad9b1df5'):
        calibration['pinned_pillow_reference'] = mean_abs_against(tensor, PINNED_REFERENCE)
        calibration['pinned_pillow_reference']['sha256'] = digest
    if NATIVE_V2.is_file() and NATIVE_MANIFEST.is_file():
        manifest = json.loads(NATIVE_MANIFEST.read_text())
        source = manifest['rows'][0]['source_sha256']
        if source == digest:
            calibration['native_v2_row01'] = mean_abs_against(tensor, NATIVE_V2)
            calibration['native_v2_row01']['source_sha256'] = source
    for item in calibration.values():
        if isinstance(item, dict):
            for key in ('l1_mean', 'max_abs'):
                if key in item:
                    item[key] = round_metric(item[key])
    return {
        'schema': 'aegis360.stage-a-image-path-tensor-check.v1',
        'model_calls': 0,
        'weights_loaded': False,
        'citations': CITATIONS,
        'processor': {key: spec[key] for key in (
            'patch_size', 'merge_size', 'temporal_patch_size', 'factor',
            'min_pixels', 'max_pixels_config', 'max_pixels_effective', 'resize_branch',
            'source_w', 'source_h', 'resized_w', 'resized_h', 'scale_x', 'scale_y',
            'shift_source_px', 'shift_processed_px', 'shift_patches', 'grid_thw',
            'patches', 'patch_length')},
        'normalization': '(uint8/255 - 0.5) / 0.5, then the temporal patch repeats that patch',
        'pillow': PIL.__version__,
        'receipts': receipts,
        'rows': rows,
        'early_bundle_sha_shared': shared_early,
        'pairs': pairs,
        'calibration': calibration,
        'verdict_rule': {
            'survives_clearly': 'max_abs>=0.25, raw-patch recall>=0.5 at 1/255, all 4 quadrants, min x span>=3',
            'vanishes': 'max_abs<=1/255 or no changed patch',
            'blurred': 'any other nonzero processed difference',
        },
    }


def pair_report(left_case, right_case, rows, spec, cache):
    report = {}
    for kind in ('bundle', 'raw'):
        left_path = Path(rows[left_case]['row-04.png'][kind]['path'])
        right_path = Path(rows[right_case]['row-04.png'][kind]['path'])
        with Image.open(left_path) as left_image, Image.open(right_path) as right_image:
            raw = raw_pair(left_image, right_image, spec)
        left_sha, left_tensor = tensor_for(left_path, spec, cache)
        right_sha, right_tensor = tensor_for(right_path, spec, cache)
        metrics = diff_metrics(left_tensor, right_tensor, spec['patch_length'],
                                {'strict': STRICT, 'one_over_255': CODE})
        processed = public_metrics(metrics, spec)
        code = processed['counts']['one_over_255']
        raw_cells = [tuple(item) for item in raw['projected_patch_cells']]
        processed_cells = []
        for name in ('top_left', 'top_right', 'bottom_left', 'bottom_right'):
            processed_cells.extend(tuple(item) for item in processed['quadrants_one_over_255'][name]['cells'])
        label = verdict(
            processed_cells, raw_cells, metrics['max_abs'],
            code['quadrants_with_change'], code['min_quadrant_x_span'])
        overlap = len(set(processed_cells) & set(raw_cells))
        report[kind] = {
            'left_sha256': left_sha,
            'right_sha256': right_sha,
            'byte_identical_png': left_sha == right_sha,
            'raw': {
                'uint8': {key: round_metric(value) for key, value in raw['uint8'].items()},
                'normalized': {key: round_metric(value) if isinstance(value, float) else value
                               for key, value in raw['normalized'].items()},
                'quadrant_changed_pixels': raw['quadrant_changed_pixels'],
                'quadrant_local_bbox': raw['quadrant_local_bbox'],
                'projected_patch_count': len(raw_cells),
            },
            'processed': processed,
            'raw_patch_recall': round_metric(overlap / len(raw_cells) if raw_cells else 0.0),
            'raw_patch_overlap': overlap,
            'verdict': label,
        }
    same_pixels = report['bundle']['left_sha256'] == report['raw']['left_sha256'] and (
        report['bundle']['right_sha256'] == report['raw']['right_sha256'])
    report['bundle_matches_raw_bytes'] = same_pixels
    return report


def main():
    document = measure()
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(document, indent=2, sort_keys=True) + '\n')
    summary = {name: document['pairs'][name]['bundle']['verdict'] for name in document['pairs']}
    print(json.dumps({'wrote': str(RESULT), 'verdict': summary,
                      'shift_processed_px': document['processor']['shift_processed_px'],
                      'shift_patches': document['processor']['shift_patches']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

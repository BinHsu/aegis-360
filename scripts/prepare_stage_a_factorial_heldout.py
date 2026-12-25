#!/usr/bin/env python3
"""Seeded held-out 2x2 factorial panels. No model calls and no network.

New artwork only. This does not reuse the seated figure, the desk, the
shelf or tree backgrounds, or the single +48 px construction.
"""

from __future__ import annotations

import functools
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw
import PIL


REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-factorial-heldout-v1'
MASTER_SEED = 8471103
PERMUTATION_SEED = 8470510
CELLS = ('F0B0', 'F1B0', 'F0B1', 'F1B1')
SPRITES = ('crate', 'wagon', 'mast', 'kite')
PAIRS = (
    ('checker', 'canal'),
    ('quarry', 'meadow'),
    ('waves', 'kiln'),
    ('diagonal', 'pebbles'),
)
# Eight F1 replicates: every magnitude and both directions, then two repeats.
F1_SHIFTS = (32, -32, 48, -48, 64, -64, 48, -64)
B1_FRACTIONS = (0.30, 0.45, 0.60, 0.75, 0.90, 0.40, 0.55, 0.70)


def _load(name):
    path = Path(__file__).resolve().parent / name
    spec = importlib.util.spec_from_file_location(name.replace('.py', ''), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK = _load('check_stage_a_factorial_heldout.py')
MAPPING_PATH = Path(__file__).resolve().parent / 'stage_a_factorial_heldout_mapping.py'
MAPPING = CHECK.MAPPING
TILE_W = CHECK.TILE_W
TILE_H = CHECK.TILE_H
PANEL_W = CHECK.PANEL_W
PANEL_H = CHECK.PANEL_H


def require_pillow():
    if PIL.__version__ != '12.2.0':
        raise RuntimeError(f'Pillow 12.2.0 required, found {PIL.__version__}')


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mapping_source_sha256() -> str:
    return sha256_bytes(MAPPING_PATH.read_bytes())


def canonical_json(document) -> bytes:
    return json.dumps(document, indent=2, sort_keys=True).encode() + b'\n'


def save_png(image: Image.Image, path: Path) -> None:
    image.save(path, format='PNG', compress_level=9, optimize=False)


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', compress_level=9, optimize=False)
    return buffer.getvalue()


def ink(blue: int):
    if blue < MAPPING.SPRITE_KEY_B_MIN or blue > 255:
        raise ValueError(blue)
    color = (255, 0, blue, 255)
    if not MAPPING.sprite_key(color):
        raise ValueError(color)
    return color


def background_color(red: int, green: int, blue: int):
    color = (red, green, blue)
    if MAPPING.sprite_key(color):
        raise ValueError(f'background collided with the sprite key: {color}')
    return color


def _reject_sprite_key(image: Image.Image, label: str) -> None:
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            if MAPPING.sprite_key(pixels[x, y]):
                raise RuntimeError(f'{label} used the sprite key at {(x, y)}')


def _audit_sprite(sprite: Image.Image, name: str) -> None:
    pixels = sprite.load()
    width, height = sprite.size
    opaque = 0
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if alpha not in (0, 255):
                raise RuntimeError(f'{name} has partial alpha at {(x, y)}')
            if alpha == 255:
                opaque += 1
                if not MAPPING.sprite_key((red, green, blue)):
                    raise RuntimeError(f'{name} ink is not the sprite key')
    if opaque < 1000:
        raise RuntimeError(f'{name} sprite is too small ({opaque} px)')


@functools.lru_cache(maxsize=None)
def _sprite(name: str) -> Image.Image:
    image = Image.new('RGBA', (TILE_W, TILE_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    body = ink(220)
    trim = ink(190)
    if name == 'crate':
        draw.rectangle((120, 70, 250, 150), fill=body)
        draw.rectangle((160, 140, 310, 210), fill=trim)
        draw.rectangle((100, 150, 200, 230), fill=body)
    elif name == 'wagon':
        draw.rectangle((150, 120, 320, 175), fill=body)
        draw.ellipse((165, 160, 215, 210), fill=trim)
        draw.ellipse((250, 160, 300, 210), fill=trim)
        draw.rectangle((320, 138, 360, 158), fill=body)
    elif name == 'mast':
        draw.rectangle((170, 36, 310, 96), fill=body)
        draw.polygon([(190, 96), (210, 96), (175, 230), (155, 230)], fill=trim)
        draw.polygon([(270, 96), (290, 96), (325, 230), (305, 230)], fill=trim)
        draw.rectangle((175, 150, 305, 172), fill=body)
    elif name == 'kite':
        draw.polygon([(220, 36), (320, 130), (220, 220), (120, 130)], fill=body)
        draw.polygon([(210, 220), (230, 220), (240, 255), (200, 255)], fill=trim)
    else:
        raise ValueError(name)
    _audit_sprite(image, name)
    return image


def paint_sprite(name: str) -> Image.Image:
    return _sprite(name).copy()


def _fill(draw, color):
    draw.rectangle((0, 0, TILE_W, TILE_H), fill=color)


@functools.lru_cache(maxsize=None)
def _background(name: str, phase: int) -> Image.Image:
    image = Image.new('RGB', (TILE_W, TILE_H))
    draw = ImageDraw.Draw(image)
    if name == 'checker':
        light = background_color(214, 176, 128)
        dark = background_color(148, 104, 62)
        inlay = background_color(96, 72, 48)
        _fill(draw, light)
        step = 30
        for y in range(-step, TILE_H + step, step):
            for x in range(-step, TILE_W + step, step):
                if ((x + phase) // step + (y + phase * 2) // step) % 2 == 0:
                    draw.rectangle(
                        (x, y, x + step - 2, y + step - 2), fill=dark)
        draw.polygon(
            [(240, 70), (360, 135), (240, 200), (120, 135)], fill=inlay)
    elif name == 'canal':
        water = background_color(54, 128, 158)
        band = background_color(186, 214, 220)
        tow = background_color(196, 168, 120)
        _fill(draw, water)
        offset = phase % 18
        for y in range(offset, 170, 18):
            draw.rectangle((0, y, TILE_W, y + 7), fill=band)
        draw.rectangle((0, 180, TILE_W, 214), fill=tow)
        draw.rectangle((0, 230, TILE_W, TILE_H), fill=background_color(36, 96, 130))
    elif name == 'quarry':
        ground = background_color(128, 132, 138)
        cut = background_color(86, 90, 96)
        block = background_color(168, 170, 174)
        _fill(draw, ground)
        for index, box in enumerate((
            (20, 24, 150, 90), (180, 40, 300, 110), (330, 20, 460, 100),
            (40, 130, 200, 210), (230, 140, 420, 230),
        )):
            dx = (phase + index * 5) % 12 - 6
            dy = (phase * 3 + index) % 10 - 5
            draw.rectangle(
                (box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy),
                fill=cut if index % 2 == 0 else block)
    elif name == 'meadow':
        grass = background_color(86, 150, 78)
        flower = background_color(214, 186, 48)
        path = background_color(168, 150, 110)
        _fill(draw, grass)
        draw.rectangle((0, 168, TILE_W, 198), fill=path)
        step = 28
        for y in range(8 + (phase % 7), TILE_H, step):
            for x in range(6 + (phase % 11), TILE_W, step):
                if 160 <= y <= 206:
                    continue
                draw.ellipse((x, y, x + 8, y + 8), fill=flower)
    elif name == 'waves':
        deep = background_color(28, 78, 130)
        crest = background_color(210, 226, 232)
        _fill(draw, deep)
        offset = phase % 16
        for y in range(offset, TILE_H, 16):
            draw.rectangle((0, y, TILE_W, min(TILE_H, y + 5)), fill=crest)
    elif name == 'kiln':
        clay = background_color(150, 64, 42)
        dome = background_color(196, 120, 72)
        _fill(draw, clay)
        step = 78
        ox = phase % 20
        oy = (phase * 2) % 16
        for y in range(18 + oy, TILE_H, step):
            for x in range(16 + ox, TILE_W, step):
                draw.ellipse((x, y, x + 46, y + 36), fill=dome)
    elif name == 'diagonal':
        amber = background_color(214, 170, 48)
        charcoal = background_color(48, 52, 58)
        _fill(draw, charcoal)
        width = 24
        for start in range(-TILE_H, TILE_W + TILE_H, width):
            color = amber if ((start // width) % 2 == 0) else charcoal
            origin = start + phase
            draw.polygon([
                (origin, 0),
                (origin + width, 0),
                (origin + width - TILE_H, TILE_H),
                (origin - TILE_H, TILE_H),
            ], fill=color)
    elif name == 'pebbles':
        shore = background_color(118, 140, 150)
        dark = background_color(70, 90, 102)
        pale = background_color(186, 196, 198)
        _fill(draw, shore)
        draw.ellipse((30, 188, 450, 236), fill=dark)
        step = 22
        for y in range(6 + (phase % 5), TILE_H, step):
            for x in range(4 + (phase % 9), TILE_W, step):
                draw.ellipse((x, y, x + 9, y + 7), fill=pale)
    else:
        raise ValueError(name)
    _reject_sprite_key(image, name)
    return image


def paint_background(name: str, phase: int) -> Image.Image:
    return _background(name, phase).copy()


def assert_fits(sprite: Image.Image, shift: int) -> None:
    bounds = sprite.getchannel('A').getbbox()
    if bounds is None:
        raise ValueError('empty sprite')
    if bounds[0] + shift < 0 or bounds[2] + shift > TILE_W:
        raise ValueError(f'foreground translation would clip horizontally: {bounds} {shift}')
    if bounds[1] < 0 or bounds[3] > TILE_H:
        raise ValueError(f'foreground would clip vertically: {bounds}')


def composite(background: Image.Image, sprite: Image.Image, shift: int) -> Image.Image:
    assert_fits(sprite, shift)
    out = background.copy()
    if shift >= 0:
        out.paste(sprite, (shift, 0), sprite)
        return out
    cropped = sprite.crop((-shift, 0, sprite.size[0], sprite.size[1]))
    out.paste(cropped, (0, 0), cropped)
    return out


def contrasting(early_rgb, proposed):
    candidates = (
        proposed[:3],
        ((early_rgb[0] + 90) % 256, 130, (early_rgb[2] + 40) % 256),
        (12, 130, 40),
        (12, 90, 40),
        (40, 130, 12),
    )
    for color in candidates:
        if color != early_rgb[:3] and not MAPPING.sprite_key(color):
            return color
    raise RuntimeError('no contrasting background color')


def repaint_fraction(early: Image.Image, late: Image.Image,
                     pattern: Image.Image, target: float) -> None:
    if target == 0:
        return
    if target < 0 or target > 1:
        raise ValueError(target)
    early_px = early.load()
    late_px = late.load()
    pattern_px = pattern.load()
    visible = []
    for y in range(TILE_H):
        for x in range(TILE_W):
            if MAPPING.sprite_key(early_px[x, y]) or MAPPING.sprite_key(late_px[x, y]):
                continue
            visible.append((x, y))
    count = int(round(target * len(visible)))
    for x, y in visible[:count]:
        late_px[x, y] = contrasting(early_px[x, y], pattern_px[x, y])


def _key_count(image: Image.Image) -> int:
    return sum(1 for pixel in image.get_flattened_data() if MAPPING.sprite_key(pixel))


def phase_for(seed: int, tile_index: int, tile_mode: str) -> int:
    if tile_mode == 'identical':
        return seed % 17
    return (seed + (tile_index + 1) * 19) % 17


def render_tile(params, tile_index: int):
    mode = params['tile_mode']
    sprite_name = params['sprite_ids'][0 if mode == 'identical' else tile_index]
    phase = phase_for(params['seed'], 0 if mode == 'identical' else tile_index, mode)
    early_bg = paint_background(params['early_background'], phase)
    sprite = paint_sprite(sprite_name)
    shift = params['shift_px']
    early = composite(early_bg, sprite, 0)
    late = composite(early_bg, sprite, shift)
    opaque = sum(1 for pixel in sprite.get_flattened_data() if pixel[3] == 255)
    if _key_count(early) != opaque or _key_count(late) != opaque:
        raise RuntimeError(f'sprite key count changed while compositing {sprite_name}')
    if params['background_replaced']:
        pattern = paint_background(params['late_background'], phase)
        repaint_fraction(early, late, pattern, float(params['replaced_fraction']))
        if _key_count(early) != opaque or _key_count(late) != opaque:
            raise RuntimeError('replacement repaint changed sprite key pixels')
    return early, late


def assemble(tiles) -> Image.Image:
    if len(tiles) != 4:
        raise ValueError(len(tiles))
    panel = Image.new('RGB', (PANEL_W, PANEL_H))
    for index, tile in enumerate(tiles):
        if tile.size != (TILE_W, TILE_H) or tile.mode != 'RGB':
            raise ValueError(f'tile {index} is {tile.mode} {tile.size}')
        panel.paste(tile, ((index % 2) * TILE_W, (index // 2) * TILE_H))
    return panel


def render_case(params):
    require_pillow()
    if params['tile_mode'] == 'identical':
        early, late = render_tile(params, 0)
        return assemble((early, early, early, early)), assemble((late, late, late, late))
    early_tiles = []
    late_tiles = []
    for index in range(4):
        early, late = render_tile(params, index)
        early_tiles.append(early)
        late_tiles.append(late)
    return assemble(early_tiles), assemble(late_tiles)


def _pair(cell: str, index: int, stratum: bool):
    present = cell[1] == '1'
    replaced = cell[3] == '1'
    if stratum:
        sprite_ids = [SPRITES[(index + tile) % 4] for tile in range(4)]
        early_name, late_name = PAIRS[index % 4]
        if present:
            shift = 32 if index == 0 else -64
        else:
            shift = 0
        fraction = 0.0 if not replaced else (0.35 if index == 0 else 0.85)
        tile_mode = 'varied'
    else:
        sprite_ids = [SPRITES[index % 4]] * 4
        early_name, late_name = PAIRS[(index + CELLS.index(cell)) % 4]
        shift = 0 if not present else F1_SHIFTS[index]
        fraction = 0.0 if not replaced else B1_FRACTIONS[index]
        tile_mode = 'identical'
    if not replaced:
        late_name = early_name
        fraction = 0.0
    return {
        'cell': cell,
        'stratum': stratum,
        'case_kind': 'stratum_s' if stratum else 'main',
        'tile_mode': tile_mode,
        'sprite_id': '+'.join(sprite_ids) if stratum else sprite_ids[0],
        'sprite_ids': sprite_ids,
        'bg_pair_id': f'{early_name}->{late_name}',
        'early_background': early_name,
        'late_background': late_name,
        'shift_px': shift,
        'replaced_fraction': fraction,
        'background_replaced': replaced,
    }


def validate_plan(plan) -> None:
    if len(plan) != 40:
        raise ValueError(f'expected 40 cases, got {len(plan)}')
    main = [item for item in plan if not item['stratum']]
    stratum = [item for item in plan if item['stratum']]
    if len(main) != 32 or len(stratum) != 8:
        raise ValueError('main/stratum split is not 32/8')
    for cell in CELLS:
        if sum(item['cell'] == cell for item in main) != 8:
            raise ValueError(f'main count for {cell}')
        if sum(item['cell'] == cell for item in stratum) != 2:
            raise ValueError(f'stratum count for {cell}')
    sprites = set()
    replacement_pairs = set()
    shifts = set()
    fractions = set()
    seeds = []
    for params in plan:
        sprites.update(params['sprite_ids'])
        seeds.append(params['seed'])
        truth = params['expected_truth']
        if truth['cell'] != params['cell']:
            raise ValueError('expectation cell does not match the plan')
        if truth['viewpoint_basis'] != 'policy_dependent':
            raise ValueError('viewpoint basis')
        if params['background_replaced']:
            if params['early_background'] == params['late_background']:
                raise ValueError('replaced pair uses one background')
            if params['replaced_fraction'] <= 0:
                raise ValueError('replaced fraction')
            replacement_pairs.add(params['bg_pair_id'])
            fractions.add(params['replaced_fraction'])
        else:
            if params['replaced_fraction'] != 0:
                raise ValueError('unreplaced fraction')
            if params['early_background'] != params['late_background']:
                raise ValueError('same-background pair differs')
        if params['cell'][1] == '0':
            if params['shift_px'] != 0:
                raise ValueError('F0 shift is not zero')
        else:
            if abs(params['shift_px']) not in (32, 48, 64):
                raise ValueError(params['shift_px'])
            shifts.add(params['shift_px'])
        if params['stratum']:
            if params['tile_mode'] != 'varied' or len(set(params['sprite_ids'])) != 4:
                raise ValueError('stratum tiles must use four sprite shapes')
        elif params['tile_mode'] != 'identical':
            raise ValueError('main cases must copy one tile')
    if len(sprites) < 4:
        raise ValueError(sprites)
    if len(replacement_pairs) < 4:
        raise ValueError(replacement_pairs)
    if not {32, -32, 48, -48, 64, -64} <= shifts:
        raise ValueError(sorted(shifts))
    if len(fractions) < 4:
        raise ValueError(fractions)
    if len(set(seeds)) != 40:
        raise ValueError('seeds are not unique')


def build_plan(master_seed: int = MASTER_SEED):
    drawn = random.Random(master_seed)
    specs = []
    for cell in CELLS:
        for index in range(8):
            specs.append(_pair(cell, index, False))
        for index in range(2):
            specs.append(_pair(cell, index, True))
    # Specs were appended cell-major with stratum mixed in. Split so the
    # recorded ids stay main m01..m32 then stratum s01..s08.
    main = [item for item in specs if not item['stratum']]
    stratum = [item for item in specs if item['stratum']]
    plan = []
    for number, params in enumerate(main, start=1):
        params['internal_id'] = f'm{number:02d}'
        plan.append(params)
    for number, params in enumerate(stratum, start=1):
        params['internal_id'] = f's{number:02d}'
        plan.append(params)
    for params in plan:
        params['seed'] = drawn.randrange(1, 2**31 - 1)
        params['master_seed'] = master_seed
        params['expected_truth'] = MAPPING.build_expectation(
            params['shift_px'], params['background_replaced'])
    validate_plan(plan)
    return plan


def write_blind_snapshot(cases: dict, snapshot_dir: Path, permutation_seed: int):
    if snapshot_dir.exists():
        raise FileExistsError(snapshot_dir)
    order = list(cases)
    random.Random(permutation_seed).shuffle(order)
    assignment = {}
    snapshot_dir.mkdir(parents=True)
    for index, internal_id in enumerate(order, start=1):
        opaque = f'c{index:02d}'
        assignment[opaque] = internal_id
        folder = snapshot_dir / opaque
        folder.mkdir()
        save_png(cases[internal_id]['early'], folder / 'early.png')
        save_png(cases[internal_id]['late'], folder / 'late.png')
    violations = CHECK.snapshot_violations(snapshot_dir)
    if violations:
        raise RuntimeError(violations)
    return {'preshuffle_order': list(cases), 'opaque_to_internal': assignment}


def produce(plan):
    """Render and verify. At most one recorded re-seed per failing case."""
    produced = []
    reseed_log = []
    failed = []
    for params in plan:
        current = dict(params)
        early, late = render_case(current)
        report = CHECK.verify_case(early, late, current)
        if not report['ok']:
            resent = dict(current)
            resent['seed'] = current['seed'] + 1
            resent['reseed_of'] = current['seed']
            early2, late2 = render_case(resent)
            report2 = CHECK.verify_case(early2, late2, resent)
            reseed_log.append({
                'internal_id': current['internal_id'],
                'first_seed': current['seed'],
                'second_seed': resent['seed'],
                'first_failures': report['failures'],
                'second_ok': report2['ok'],
                'second_failures': report2['failures'],
            })
            if report2['ok']:
                current, early, late, report = resent, early2, late2, report2
            else:
                failed.append({
                    'internal_id': current['internal_id'],
                    'failures': report2['failures'],
                    'max_displacement_error_px': report2['max_displacement_error_px'],
                    'replaced_fraction_error': report2['replaced_fraction_error'],
                })
                continue
        produced.append({
            'params': current, 'early': early, 'late': late, 'report': report,
        })
    return produced, reseed_log, failed


def _counts(produced):
    counts = {}
    for cell in CELLS:
        counts[cell] = {
            'main': sum(item['params']['cell'] == cell and not item['params']['stratum']
                        for item in produced),
            'stratum_s': sum(item['params']['cell'] == cell and item['params']['stratum']
                             for item in produced),
        }
    return counts


def generate(stage: Path = STAGE, master_seed: int = MASTER_SEED,
             permutation_seed: int = PERMUTATION_SEED):
    require_pillow()
    if not ROOT.is_dir():
        raise FileNotFoundError(ROOT)
    if stage.exists():
        raise FileExistsError(stage)
    # Hash the mapping from its source bytes before any image is rendered.
    mapping_bytes = MAPPING_PATH.read_bytes()
    mapping_sha = sha256_bytes(mapping_bytes)
    private = stage / 'private'
    private.mkdir(parents=True, mode=0o700)
    os.chmod(stage, 0o700)
    os.chmod(private, 0o700)
    (private / 'mapping.py').write_bytes(mapping_bytes)
    (private / 'mapping.sha256').write_text(mapping_sha + '\n')
    if any(stage.rglob('*.png')):
        raise RuntimeError('png existed before generation')
    plan = build_plan(master_seed)
    cases_dir = private / 'cases'
    cases_dir.mkdir(mode=0o700)
    for params in plan:
        folder = cases_dir / params['internal_id']
        folder.mkdir()
        (folder / 'params.json').write_bytes(canonical_json(params))
    if any(stage.rglob('*.png')):
        raise RuntimeError('png existed before generation')
    produced, reseed_log, failed = produce(plan)
    for item in produced:
        folder = cases_dir / item['params']['internal_id']
        (folder / 'params.json').write_bytes(canonical_json(item['params']))
        save_png(item['early'], folder / 'early.png')
        save_png(item['late'], folder / 'late.png')
    verification = {
        'mapping_sha256': mapping_sha,
        'mapping_hashed_before_images': True,
        'displacement_tolerance_px': MAPPING.DISPLACEMENT_TOLERANCE_PX,
        'replaced_fraction_tolerance': MAPPING.REPLACED_FRACTION_TOLERANCE,
        'replaced_fraction_definition': MAPPING.REPLACED_FRACTION_DEFINITION,
        'cases': [
            {
                'internal_id': item['params']['internal_id'],
                'cell': item['params']['cell'],
                'stratum': item['params']['stratum'],
                'seed': item['params']['seed'],
                'shift_px': item['params']['shift_px'],
                'replaced_fraction': item['params']['replaced_fraction'],
                'ok': item['report']['ok'],
                'max_displacement_error_px': item['report']['max_displacement_error_px'],
                'replaced_fraction_measured': item['report']['replaced_fraction_measured'],
                'replaced_fraction_error': item['report']['replaced_fraction_error'],
                'per_tile': item['report']['per_tile'],
                'failures': item['report']['failures'],
            }
            for item in produced
        ],
        'failed': failed,
    }
    (private / 'verification.json').write_bytes(canonical_json(verification))
    (private / 'reseed-log.json').write_bytes(canonical_json({
        'rounds': reseed_log,
        'maximum_rounds_per_case': 1,
    }))
    snapshot_cases = {
        item['params']['internal_id']: {'early': item['early'], 'late': item['late']}
        for item in produced
    }
    permutation = write_blind_snapshot(
        snapshot_cases, stage / 'blind-snapshot', permutation_seed)
    permutation['permutation_seed'] = permutation_seed
    (private / 'permutation.json').write_bytes(canonical_json(permutation))
    manifest_files = []
    for path in sorted(stage.rglob('*.png')):
        data = path.read_bytes()
        manifest_files.append({
            'path': path.relative_to(stage).as_posix(),
            'bytes': len(data),
            'sha256': sha256_bytes(data),
        })
    manifest = {'files': manifest_files}
    payload = canonical_json(manifest)
    manifest_sha = sha256_bytes(payload)
    (private / 'manifest.json').write_bytes(payload)
    (private / 'manifest.sha256').write_text(manifest_sha + '\n')
    if sha256_bytes((private / 'manifest.json').read_bytes()) != manifest_sha:
        raise RuntimeError('manifest hash does not match the written file')
    if (private / 'mapping.sha256').read_text().strip() != mapping_sha:
        raise RuntimeError('mapping hash changed during generation')
    errors = [item['report']['max_displacement_error_px'] for item in produced]
    fraction_errors = [item['report']['replaced_fraction_error'] for item in produced]
    snapshot_list = sorted(
        path.relative_to(stage / 'blind-snapshot').as_posix()
        for path in (stage / 'blind-snapshot').rglob('*.png')
    )
    summary = {
        'stage': str(stage),
        'model_calls': 0,
        'observers_run': 0,
        'acceptance_authority': False,
        'pillow': PIL.__version__,
        'master_seed': master_seed,
        'permutation_seed': permutation_seed,
        'mapping_sha256': mapping_sha,
        'manifest_sha256': manifest_sha,
        'png_count': len(manifest_files),
        'snapshot_file_count': len(snapshot_list),
        'snapshot_files': snapshot_list,
        'counts': _counts(produced),
        'verified_cases': len(produced),
        'failed_cases': failed,
        'reseed_rounds': reseed_log,
        'max_displacement_error_px': max(errors) if errors else None,
        'max_replaced_fraction_error': max(fraction_errors) if fraction_errors else None,
    }
    (private / 'summary.json').write_bytes(canonical_json(summary))
    violations = CHECK.snapshot_violations(stage / 'blind-snapshot')
    if violations:
        raise RuntimeError(violations)
    return summary


def main():
    summary = generate()
    print(json.dumps({
        'verified_cases': summary['verified_cases'],
        'failed_cases': len(summary['failed_cases']),
        'reseed_rounds': len(summary['reseed_rounds']),
        'max_displacement_error_px': summary['max_displacement_error_px'],
        'max_replaced_fraction_error': summary['max_replaced_fraction_error'],
        'mapping_sha256': summary['mapping_sha256'],
        'manifest_sha256': summary['manifest_sha256'],
        'snapshot_file_count': summary['snapshot_file_count'],
        'counts': summary['counts'],
    }, sort_keys=True))


if __name__ == '__main__':
    sys.exit(main())

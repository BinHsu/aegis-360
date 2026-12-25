#!/usr/bin/env python3
"""Measure held-out factorial PNGs against their generation parameters.

No model calls and no network. The displacement and replaced-fraction
contracts live in stage_a_factorial_heldout_mapping.py.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import re


TILE_W = 480
TILE_H = 270
PANEL_W = 960
PANEL_H = 540
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
TEXT_CHUNKS = {b'tEXt', b'iTXt', b'zTXt'}
ALLOWED_SNAPSHOT_FILE = re.compile(r'^c\d{2}/(early|late)\.png$')
ALLOWED_SNAPSHOT_DIR = re.compile(r'^c\d{2}$')
FORBIDDEN_TOKENS = (
    'f0b0', 'f1b0', 'f0b1', 'f1b1',
    'stratum', 'sprite', 'shift', 'seed',
    'foreground', 'setting', 'viewpoint',
    'abstain', 'story', 'semantic', 'cell',
    'label', 'params', 'mapping', 'truth',
    'heldout', 'factorial',
)


def _load_mapping():
    path = Path(__file__).resolve().parent / 'stage_a_factorial_heldout_mapping.py'
    spec = importlib.util.spec_from_file_location(
        'stage_a_factorial_heldout_mapping', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MAPPING = _load_mapping()


def is_sprite_key(pixel) -> bool:
    return MAPPING.sprite_key(pixel)


def iter_tiles(image):
    if image.size != (PANEL_W, PANEL_H) or image.mode != 'RGB':
        raise ValueError(f'expected RGB {PANEL_W}x{PANEL_H}, got {image.mode} {image.size}')
    for index in range(4):
        origin_x = (index % 2) * TILE_W
        origin_y = (index // 2) * TILE_H
        yield index, image.crop((origin_x, origin_y, origin_x + TILE_W, origin_y + TILE_H))


def measure_replaced_fraction(early, late):
    """Return (fraction, changed_count, visible_count) for one panel."""
    if early.size != late.size or early.mode != 'RGB' or late.mode != 'RGB':
        raise ValueError('early/late panels do not match')
    early_px = early.load()
    late_px = late.load()
    width, height = early.size
    visible = 0
    changed = 0
    for y in range(height):
        for x in range(width):
            early_rgb = early_px[x, y]
            late_rgb = late_px[x, y]
            if is_sprite_key(early_rgb) or is_sprite_key(late_rgb):
                continue
            visible += 1
            if early_rgb != late_rgb:
                changed += 1
    if visible == 0:
        raise ValueError('no background pixels outside the sprite key')
    return changed / visible, changed, visible


def _key_points(tile):
    pixels = tile.load()
    width, height = tile.size
    xs = []
    ys = []
    for y in range(height):
        for x in range(width):
            if is_sprite_key(pixels[x, y]):
                xs.append(x)
                ys.append(y)
    return xs, ys


def tile_displacement(early_tile, late_tile, shift_px: int):
    early_xs, early_ys = _key_points(early_tile)
    late_xs, late_ys = _key_points(late_tile)
    count = len(early_xs)
    detail = {
        'early_key_count': count,
        'late_key_count': len(late_xs),
    }
    if count == 0 or len(late_xs) != count:
        detail.update({
            'centroid_dx': None,
            'centroid_dy': None,
            'bbox_dx': None,
            'bbox_dy': None,
            'error_px': 1_000_000.0,
        })
        return 1_000_000.0, detail
    dx_num = sum(late_xs) - sum(early_xs)
    dy_num = sum(late_ys) - sum(early_ys)
    centroid_error = max(abs(dx_num - count * shift_px), abs(dy_num)) / count
    bbox_dx = min(late_xs) - min(early_xs)
    bbox_dy = min(late_ys) - min(early_ys)
    bbox_error = max(abs(bbox_dx - shift_px), abs(bbox_dy))
    error = max(centroid_error, float(bbox_error))
    detail.update({
        'centroid_dx': dx_num / count,
        'centroid_dy': dy_num / count,
        'bbox_dx': bbox_dx,
        'bbox_dy': bbox_dy,
        'error_px': error,
    })
    return error, detail


def keyed_records(image):
    """Sprite-key pixels as (x, y, rgb), full-panel coordinates."""
    pixels = image.load()
    width, height = image.size
    records = []
    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            if is_sprite_key(pixel):
                records.append((x, y, pixel))
    return records


def verify_case(early, late, params) -> dict:
    failures = []
    try:
        fraction, changed, visible = measure_replaced_fraction(early, late)
    except ValueError as error:
        return {
            'ok': False,
            'max_displacement_error_px': 1_000_000.0,
            'replaced_fraction_measured': None,
            'replaced_fraction_changed_pixels': 0,
            'replaced_fraction_visible_pixels': 0,
            'replaced_fraction_error': None,
            'per_tile': [],
            'failures': [str(error)],
        }
    target = params['replaced_fraction']
    if type(target) not in (int, float):
        failures.append('replaced_fraction type')
        fraction_error = 1_000_000.0
    else:
        fraction_error = abs(fraction - float(target))
        if fraction_error > MAPPING.REPLACED_FRACTION_TOLERANCE:
            failures.append(
                f'replaced fraction error {fraction_error:.6f} exceeds '
                f'{MAPPING.REPLACED_FRACTION_TOLERANCE}'
            )
    shift = params['shift_px']
    if type(shift) is not int:
        failures.append('shift_px type')
        shift = 0
    max_error = 0.0
    per_tile = []
    early_bytes = []
    late_bytes = []
    try:
        paired = list(zip(iter_tiles(early), iter_tiles(late)))
    except ValueError as error:
        failures.append(str(error))
        paired = []
    if len(paired) != 4:
        failures.append('expected 4 tiles')
    for (index, early_tile), (_late_index, late_tile) in paired:
        error, detail = tile_displacement(early_tile, late_tile, shift)
        detail['index'] = index
        per_tile.append(detail)
        max_error = max(max_error, error)
        early_bytes.append(early_tile.tobytes())
        late_bytes.append(late_tile.tobytes())
        if error > MAPPING.DISPLACEMENT_TOLERANCE_PX:
            failures.append(f'tile {index} displacement {error} px exceeds 2')
    mode = params['tile_mode']
    if mode == 'identical':
        if len(set(early_bytes)) != 1 or len(set(late_bytes)) != 1:
            failures.append('identical tiles differ')
    elif mode == 'varied':
        if len(set(early_bytes)) != 4 or len(set(late_bytes)) != 4:
            failures.append('varied tiles are not all distinct')
    else:
        failures.append(f'unknown tile_mode {mode!r}')
    return {
        'ok': not failures,
        'max_displacement_error_px': max_error,
        'replaced_fraction_measured': fraction,
        'replaced_fraction_changed_pixels': changed,
        'replaced_fraction_visible_pixels': visible,
        'replaced_fraction_error': fraction_error,
        'per_tile': per_tile,
        'failures': failures,
    }


def png_text_chunk_payloads(data: bytes) -> list[str]:
    if not data.startswith(PNG_SIGNATURE):
        return ['not a png']
    payloads = []
    index = 8
    while index + 12 <= len(data):
        length = int.from_bytes(data[index:index + 4], 'big')
        if index + 12 + length > len(data):
            payloads.append('truncated png')
            break
        kind = data[index + 4:index + 8]
        chunk = data[index + 8:index + 8 + length]
        if kind in TEXT_CHUNKS:
            payloads.append(chunk.decode('latin1', 'replace'))
        index += 12 + length
        if kind == b'IEND':
            break
    return payloads


def snapshot_violations(snapshot_dir: Path) -> list[str]:
    """Return blind-snapshot leaks. An empty list means the directory is safe."""
    violations = []
    if not snapshot_dir.is_dir():
        return ['snapshot directory is missing']
    files = [path for path in snapshot_dir.rglob('*') if path.is_file()]
    dirs = [path for path in snapshot_dir.rglob('*') if path.is_dir()]
    if not files:
        violations.append('snapshot has no files')
    for directory in dirs:
        rel = directory.relative_to(snapshot_dir).as_posix()
        if ALLOWED_SNAPSHOT_DIR.fullmatch(rel) is None:
            violations.append(f'unexpected directory {rel}')
        for token in FORBIDDEN_TOKENS:
            if token in rel.lower():
                violations.append(f'forbidden token {token} in directory {rel}')
    for path in files:
        rel = path.relative_to(snapshot_dir).as_posix()
        if ALLOWED_SNAPSHOT_FILE.fullmatch(rel) is None:
            violations.append(f'unexpected file {rel}')
        for token in FORBIDDEN_TOKENS:
            if token in rel.lower():
                violations.append(f'forbidden token {token} in {rel}')
        payloads = png_text_chunk_payloads(path.read_bytes())
        for payload in payloads:
            violations.append(f'text chunk in {rel}')
            for token in FORBIDDEN_TOKENS:
                if token in payload.lower():
                    violations.append(f'forbidden token {token} in text of {rel}')
    return violations

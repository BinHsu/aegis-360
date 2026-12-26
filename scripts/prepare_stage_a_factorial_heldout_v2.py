#!/usr/bin/env python3
"""Draft v2 held-out 2x2 factorial panels. No model calls and no network.

Compare decoded RGB panels, including a reconstruction of the pinned v1 plan.
Synthetic separation does not resolve the ADR 0012 background-swamping question.
"""

from __future__ import annotations

import argparse
import functools
import importlib.util
import json
import os
from pathlib import Path
import random
import sys

from PIL import Image, ImageChops, ImageDraw
import PIL


REPO = Path(__file__).resolve().parents[1]
STAGE = REPO / 'outputs/stage-a-factorial-heldout-v2'
V1_FREEZE = REPO / 'docs/experiments/stage-a-factorial-heldout-freeze-v1.json'
V1_FREEZE_SHA256 = '979efe19477387366b5f8218e507c4f43e8f7995122187933edead9419992e5d'
MASTER_SEED = 90417263
PERMUTATION_SEED = 36251908
MAX_RESEEDS_PER_CASE = 8
# Full (x, y) offset range per background. A 1 means the artwork does not
# vary along that axis (diagonal: a y offset equals an x offset).
PERIODS = {
    'checker': (60, 60),
    'canal': (1, 18),
    'quarry': (12, 10),
    'meadow': (28, 28),
    'waves': (1, 16),
    'kiln': (78, 78),
    'diagonal': (48, 1),
    'pebbles': (22, 22),
}


def _load(name):
    path = Path(__file__).resolve().parent / name
    spec = importlib.util.spec_from_file_location(name.replace('.py', ''), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V1 = _load('prepare_stage_a_factorial_heldout.py')
MAPPING = V1.MAPPING
TILE_W = V1.TILE_W
TILE_H = V1.TILE_H


class DedupeError(RuntimeError):
    """No acceptable set within the re-seed bound. Carries the attempt log."""

    def __init__(self, message, reseed_log=()):
        super().__init__(message)
        self.reseed_log = list(reseed_log)


def phase_xy(seed: int, tile_index: int, name: str):
    """Independent offsets over the full period, per tile and background."""
    drawn = random.Random(f'{seed}/{tile_index}/{name}')
    period_x, period_y = PERIODS[name]
    return drawn.randrange(period_x), drawn.randrange(period_y)


def draw_background(name: str, ox: int, oy: int) -> Image.Image:
    """v1 artwork at a true pixel offset. Offset (0, 0) equals v1 phase 0."""
    color = V1.background_color
    if name in ('canal', 'waves'):
        return V1.paint_background(name, oy)
    if name == 'diagonal':
        return V1.paint_background(name, ox)
    image = Image.new('RGB', (TILE_W, TILE_H))
    draw = ImageDraw.Draw(image)
    if name == 'checker':
        V1._fill(draw, color(214, 176, 128))
        step = 30
        for row in range(-2, TILE_H // step + 1):
            for column in range(-2, TILE_W // step + 1):
                if (row + column) % 2 == 0:
                    x, y = column * step + ox, row * step + oy
                    draw.rectangle(
                        (x, y, x + step - 2, y + step - 2), fill=color(148, 104, 62))
        draw.polygon([(240, 70), (360, 135), (240, 200), (120, 135)],
                     fill=color(96, 72, 48))
    elif name == 'quarry':
        V1._fill(draw, color(128, 132, 138))
        for index, box in enumerate((
            (20, 24, 150, 90), (180, 40, 300, 110), (330, 20, 460, 100),
            (40, 130, 200, 210), (230, 140, 420, 230),
        )):
            dx = (ox + index * 5) % 12 - 6
            dy = (oy + index) % 10 - 5
            draw.rectangle(
                (box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy),
                fill=color(86, 90, 96) if index % 2 == 0 else color(168, 170, 174))
    elif name == 'meadow':
        V1._fill(draw, color(86, 150, 78))
        draw.rectangle((0, 168, TILE_W, 198), fill=color(168, 150, 110))
        for y in range(8 + oy - 28, TILE_H, 28):
            for x in range(6 + ox - 28, TILE_W, 28):
                if not 160 <= y <= 206:
                    draw.ellipse((x, y, x + 8, y + 8), fill=color(214, 186, 48))
    elif name == 'kiln':
        V1._fill(draw, color(150, 64, 42))
        for y in range(18 + oy - 78, TILE_H, 78):
            for x in range(16 + ox - 78, TILE_W, 78):
                draw.ellipse((x, y, x + 46, y + 36), fill=color(196, 120, 72))
    elif name == 'pebbles':
        V1._fill(draw, color(118, 140, 150))
        draw.ellipse((30, 188, 450, 236), fill=color(70, 90, 102))
        for y in range(6 + oy - 22, TILE_H, 22):
            for x in range(4 + ox - 22, TILE_W, 22):
                draw.ellipse((x, y, x + 9, y + 7), fill=color(186, 196, 198))
    else:
        raise ValueError(name)
    return image


@functools.lru_cache(maxsize=None)
def _background(name: str, ox: int, oy: int) -> Image.Image:
    image = draw_background(name, ox, oy)
    V1._reject_sprite_key(image, name)
    return image


def paint_background(name: str, ox: int, oy: int) -> Image.Image:
    return _background(name, ox, oy).copy()


def _v2_renderer():
    """Isolate v2 phase and repaint changes from the frozen generator."""
    module = _load('prepare_stage_a_factorial_heldout.py')
    module.phase_for = lambda seed, tile_index, _tile_mode: (seed, tile_index)
    module.paint_background = lambda name, phase: paint_background(
        name, *phase_xy(*phase, name))
    module._pair = _pair
    original_tile = module.render_tile
    module.render_tile = lambda params, tile: (
        _replacement_tile(params, tile) if params['background_replaced']
        else original_tile(params, tile))
    return module


REPLACED_FRACTION_DEFINITION = (
    'Fraction of late non-sprite pixels differing from the unobstructed '
    'early background, including the vacated footprint. In B1 every vacated '
    'pixel must change, independently of the fraction tolerance.'
)


def _pair(cell, index, stratum):
    params = V1._pair(cell, index, stratum)
    if params['background_replaced']:
        # Mirror each main sprite's second trial. Both arms have the same
        # distribution of starting and ending positions. Choose these before
        # build_plan derives the expectations from the actual displacement.
        shifts = (32, -32) if stratum else (32, -32, 48, -64, -32, 32, -48, 64)
        shift = shifts[index]
        params['late_offset_px'] = shift // 2
        params['shift_px'] = shift if cell == 'F1B1' else 0
    return params


def _replacement_tile(params, tile):
    index = 0 if params['tile_mode'] == 'identical' else tile
    def plate(key):
        name = params[key]
        return paint_background(name, *phase_xy(params['seed'], index, name))

    background = plate('early_background')
    sprite = V1.paint_sprite(params['sprite_ids'][index])
    end = params['late_offset_px']
    early = V1.composite(background, sprite, end - params['shift_px'])
    late = V1.composite(background, sprite, end)
    # Both arms paint around the opposite endpoint, even when stationary.
    # For a moving sprite this rectangle contains every vacated pixel.
    left, top, right, bottom = sprite.getchannel('A').getbbox()
    bounds = (left - end, top, right - 1 - end, bottom - 1)
    repaint_fraction(bounds, late, plate('late_background'), params['replaced_fraction'])
    return early, late


def repaint_fraction(bounds, late, pattern, target):
    left, top, right, bottom = bounds
    after, paint = late.load(), pattern.load()
    rings = [[] for _ in range(max(TILE_W, TILE_H))]
    for y in range(TILE_H):
        for x in range(TILE_W):
            if not MAPPING.sprite_key(after[x, y]):
                rings[max(0, left-x, x-right, top-y, y-bottom)].append((x, y))
    remaining = round(target * sum(map(len, rings)))
    if remaining < len(rings[0]) or target > 1:
        raise ValueError('replacement cannot cover sprite rectangle')
    for ring in rings:
        for point in ring[:remaining]:
            after[point] = V1.contrasting(after[point], paint[point])
        remaining -= len(ring)
        if remaining <= 0:
            break


RENDER = _v2_renderer()
RENDER.MAPPING.REPLACED_FRACTION_DEFINITION = REPLACED_FRACTION_DEFINITION


def bare_background(params):
    return V1.assemble([
        paint_background(params['early_background'], *phase_xy(
            params['seed'], 0 if params['tile_mode'] == 'identical' else tile,
            params['early_background'])) for tile in range(4)])


def verify_case(early, late, params):
    # Reuse v1 displacement and tile checks with an isolated fraction oracle.
    checker = _load('check_stage_a_factorial_heldout.py')
    bare = bare_background(params)
    measure = checker.measure_replaced_fraction
    checker.measure_replaced_fraction = lambda first, last: measure(bare, last)
    report = checker.verify_case(early, late, params)
    if params['background_replaced'] and early.size == late.size == bare.size:
        for old, new, background in zip(early.get_flattened_data(),
                                       late.get_flattened_data(),
                                       bare.get_flattened_data()):
            if MAPPING.sprite_key(old) and new == background:
                report['failures'].append('old background in vacated footprint')
                report['ok'] = False
                break
    return report


def pixel_hash(image):
    if image.mode != 'RGB' or image.size != (V1.PANEL_W, V1.PANEL_H):
        raise ValueError('expected RGB panel')
    return V1.sha256_bytes(image.tobytes())


def disk_hash(path):
    with Image.open(path) as image:
        return pixel_hash(image)


def render_case(params):
    return RENDER.render_case(params)


def load_v1_records():
    """Reconstruct v1 by frozen opaque assignment, independent of PNG codec."""
    if V1.sha256_bytes(Path(V1.__file__).read_bytes()) != (
            'cab76a067c827b9d81a0bf4aacfc2d6e4118cbcc7a48f785684e223259ee474f'):
        raise RuntimeError('v1 reconstruction source changed')
    data = V1_FREEZE.read_bytes()
    if V1.sha256_bytes(data) != V1_FREEZE_SHA256:
        raise RuntimeError('v1 freeze file changed')
    plan = {item['internal_id']: item for item in V1.build_plan()}
    records = []
    for case in json.loads(data)['cases']:
        params = plan[case['internal_id']]
        if params['cell'] != case['cell']:
            raise RuntimeError('v1 cell mismatch')
        early, late = V1.render_case(params)
        records.append({'case_id': case['opaque_id'], 'cell': case['cell'],
                        'early': pixel_hash(early), 'late': pixel_hash(late)})
    return records


MIN_CHANGED = 0.03
MIN_OFFSET = 2


def separation(first, second):
    a, b = first['params'], second['params']
    name = a['early_background']
    if name != b['early_background'] or a['sprite_ids'] != b['sprite_ids']:
        return None
    red, green, blue = ImageChops.difference(first['early'], second['early']).split()
    peak = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    distances = []
    for tile in range(1 if a['tile_mode'] == 'identical' else 4):
        ax, ay = phase_xy(a['seed'], tile, name)
        bx, by = phase_xy(b['seed'], tile, name)
        w, h = PERIODS[name]
        # Checker parity is also invariant under a half-period diagonal shift.
        distances.append(min(max(min((x-y) % n, (y-x) % n)
                                 for x, y, n in ((ax, bx+d, w), (ay, by+d, h)))
                             for d in ((0, 30) if name == 'checker' else (0,))))
    return {'cases': [a['internal_id'], b['internal_id']],
            'early_background': name, 'offset_px': max(distances),
            'changed_pixel_fraction': 1 - peak.histogram()[0] / (peak.width * peak.height)}


def dedupe_violations(records, forbidden=frozenset()):
    """Return every duplicate-image defect. An empty list means clean."""
    violations = []
    by_sha = {}
    by_pair = {}
    ids = [record['case_id'] for record in records]
    for case_id in sorted({item for item in ids if ids.count(item) > 1}):
        violations.append({'kind': 'repeated_case_id', 'cases': [case_id]})
    for index, record in enumerate(records):
        early, late = record['early'], record['late']
        if (early == late) != (record['cell'] == 'F0B0'):
            violations.append({
                'kind': 'early_late_equal' if early == late else 'early_late_differ',
                'cases': [record['case_id']],
            })
        by_pair.setdefault((early, late), []).append(index)
        for sha in {early, late}:
            by_sha.setdefault(sha, []).append(index)
    for kind, groups in (('duplicate_pair', by_pair), ('shared_png', by_sha)):
        for key, members in groups.items():
            if len(members) > 1:
                violations.append({
                    'kind': kind,
                    'cases': sorted(records[index]['case_id'] for index in members),
                    'sha256': list(key) if kind == 'duplicate_pair' else key,
                })
    for sha in sorted(set(by_sha) & set(forbidden)):
        violations.append({
            'kind': 'forbidden_png',
            'cases': sorted(records[index]['case_id'] for index in by_sha[sha]),
            'sha256': sha,
        })
    return violations


def produce(plan, forbidden, max_reseeds: int = MAX_RESEEDS_PER_CASE):
    """Render, dedupe and verify in plan order. Fails closed on any case."""
    produced = []
    records = []
    reseed_log = []
    for params in plan:
        for attempt in range(max_reseeds + 1):
            current = dict(params)
            if attempt:
                current['seed'] = params['seed'] + attempt
                current['reseed_of'] = params['seed']
            early, late = render_case(current)
            png = {'early': V1.png_bytes(early), 'late': V1.png_bytes(late)}
            record = {
                'case_id': current['internal_id'],
                'cell': current['cell'],
                'early': pixel_hash(early),
                'late': pixel_hash(late),
            }
            reasons = dedupe_violations(records + [record], forbidden)
            if not reasons:
                for prior in produced:
                    pair = separation(prior, {'params': current, 'early': early})
                    if pair and (pair['changed_pixel_fraction'] < MIN_CHANGED
                                 or pair['offset_px'] < MIN_OFFSET):
                        reasons.append({'kind': 'near_duplicate', **pair})
            if not reasons:
                report = verify_case(early, late, current)
                if report['ok']:
                    break
                reasons = [{'kind': 'verifier', 'cases': [current['internal_id']],
                            'failures': report['failures']}]
            reseed_log.append({
                'internal_id': current['internal_id'],
                'attempt': attempt,
                'rejected_seed': current['seed'],
                'reasons': reasons,
            })
        else:
            raise DedupeError(
                f"{params['internal_id']} exhausted {max_reseeds} re-seeds: "
                f"{reseed_log[-1]['reasons']}", reseed_log)
        records.append(record)
        produced.append({
            'params': current, 'early': early, 'late': late,
            'png': png, 'report': report, 'record': record,
        })
    return produced, reseed_log


def disk_records(snapshot_dir: Path, assignment: dict, cells: dict):
    """Hash the written blind PNGs, keyed by their opaque ids."""
    return [
        {
            'case_id': opaque,
            'cell': cells[internal_id],
            'early': disk_hash(snapshot_dir / opaque / 'early.png'),
            'late': disk_hash(snapshot_dir / opaque / 'late.png'),
        }
        for opaque, internal_id in assignment.items()
    ]


def nearest_early_pairs(produced):
    """Changed-pixel fraction for early pairs with equal sprites and background."""
    pairs = []
    for index, first in enumerate(produced):
        for second in produced[index + 1:]:
            pair = separation(first, second)
            if pair:
                pairs.append(pair)
    return sorted(pairs, key=lambda item: item['changed_pixel_fraction'])


def generate(stage: Path = STAGE, master_seed: int = MASTER_SEED,
             permutation_seed: int = PERMUTATION_SEED):
    V1.require_pillow()
    if not stage.parent.is_dir():
        raise FileNotFoundError(stage.parent)
    if stage.exists():
        raise FileExistsError(stage)
    # Hash the mapping from its source bytes before any image is rendered.
    mapping_bytes = V1.MAPPING_PATH.read_bytes() + (
        f'\nREPLACED_FRACTION_DEFINITION = {REPLACED_FRACTION_DEFINITION!r}\n'
    ).encode()
    mapping_sha = V1.sha256_bytes(mapping_bytes)
    private = stage / 'private'
    private.mkdir(parents=True, mode=0o700)
    os.chmod(stage, 0o700)
    (private / 'mapping.py').write_bytes(mapping_bytes)
    (private / 'mapping.sha256').write_text(mapping_sha + '\n')
    v1_records = load_v1_records()
    forbidden = {record[side] for record in v1_records for side in ('early', 'late')}
    plan = RENDER.build_plan(master_seed)
    (private / 'plan.json').write_bytes(V1.canonical_json(plan))
    try:
        produced, reseed_log = produce(plan, forbidden)
    except DedupeError as error:
        (private / 'reseed-log.json').write_bytes(V1.canonical_json({
            'maximum_reseeds_per_case': MAX_RESEEDS_PER_CASE,
            'exhausted': True, 'rejections': error.reseed_log}))
        raise
    V1.validate_plan([item['params'] for item in produced])
    (private / 'reseed-log.json').write_bytes(V1.canonical_json({
        'maximum_reseeds_per_case': MAX_RESEEDS_PER_CASE,
        'exhausted': False, 'rejections': reseed_log}))
    cases = []
    for item in produced:
        params = item['params']
        folder = private / 'cases' / params['internal_id']
        folder.mkdir(parents=True)
        (folder / 'params.json').write_bytes(V1.canonical_json(params))
        for side, data in item['png'].items():
            (folder / f'{side}.png').write_bytes(data)
        tiles = 1 if params['tile_mode'] == 'identical' else 4
        cases.append({
            **{key: params[key] for key in (
                'internal_id', 'cell', 'stratum', 'seed', 'shift_px', 'replaced_fraction')},
            'late_offset_px': params.get('late_offset_px', params['shift_px']),
            'early_phase_xy': [
                phase_xy(params['seed'], tile, params['early_background'])
                for tile in range(tiles)],
            'early_sha256': item['record']['early'],
            'late_sha256': item['record']['late'],
            **item['report'],
        })
    (private / 'verification.json').write_bytes(V1.canonical_json({
        'mapping_sha256': mapping_sha,
        'mapping_hashed_before_images': True,
        'displacement_tolerance_px': MAPPING.DISPLACEMENT_TOLERANCE_PX,
        'replaced_fraction_definition': REPLACED_FRACTION_DEFINITION,
        'replaced_fraction_tolerance': MAPPING.REPLACED_FRACTION_TOLERANCE,
        'cases': cases,
    }))
    snapshot = stage / 'blind-snapshot'
    permutation = V1.write_blind_snapshot({
        item['params']['internal_id']: {'early': item['early'], 'late': item['late']}
        for item in produced
    }, snapshot, permutation_seed)
    permutation['permutation_seed'] = permutation_seed
    (private / 'permutation.json').write_bytes(V1.canonical_json(permutation))
    # Final gate: hash what was written, not what was rendered.
    assignment = permutation['opaque_to_internal']
    written = disk_records(
        snapshot, assignment,
        {item['params']['internal_id']: item['params']['cell'] for item in produced})
    violations = dedupe_violations(written, forbidden)
    if violations or len(written) != len(plan):
        raise DedupeError(f'written set rejected: {violations}', reseed_log)
    rendered = {item['record']['case_id']: item['record'] for item in produced}
    for record in written:
        source = rendered[assignment[record['case_id']]]
        if (record['early'], record['late']) != (source['early'], source['late']):
            raise RuntimeError(f"{record['case_id']} differs from its verified render")
    manifest = V1.canonical_json({'files': [
        {
            'path': path.relative_to(stage).as_posix(),
            'pixel_sha256': disk_hash(path),
            'bytes': path.stat().st_size,
            'sha256': V1.sha256_bytes(path.read_bytes()),
        }
        for path in sorted(stage.rglob('*.png'))
    ]})
    (private / 'manifest.json').write_bytes(manifest)
    hashes = {record[side] for record in written for side in ('early', 'late')}
    summary = {
        'status': 'draft_unfrozen_unrun',
        'acceptance_authority': False,
        'model_calls': 0,
        'pillow': PIL.__version__,
        'master_seed': master_seed,
        'permutation_seed': permutation_seed,
        'mapping_sha256': mapping_sha,
        'manifest_sha256': V1.sha256_bytes(manifest),
        'verified_cases': len(produced),
        'counts': V1._counts(produced),
        'hash_basis': '960x540 RGB row-major bytes',
        'minimum_changed_fraction': MIN_CHANGED,
        'minimum_offset_px': MIN_OFFSET,
        'distinct_png': len(hashes),
        'distinct_pairs': len({(item['early'], item['late']) for item in written}),
        'v1_png_overlap': len(hashes & forbidden),
        'reseeds_used': len(reseed_log),
        'max_displacement_error_px': max(
            item['report']['max_displacement_error_px'] for item in produced),
        'max_replaced_fraction_error': max(
            item['report']['replaced_fraction_error'] for item in produced),
        'nearest_early_pairs': nearest_early_pairs(produced),
    }
    (private / 'summary.json').write_bytes(V1.canonical_json(summary))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=STAGE)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    summary = generate(args.output)
    summary['nearest_early_pairs'] = summary['nearest_early_pairs'][:3]
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    sys.exit(main())

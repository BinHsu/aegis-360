#!/usr/bin/env python3
"""Draft v2 held-out 2x2 factorial panels. No model calls and no network.

v1 snapped the checker phase to its 30 px step, so 17 phases gave two
patterns and several cases shared a PNG. v2 draws sub-step x and y offsets
over the full pattern period and rejects any PNG that appears in two cases or
in the frozen v1 set. Truth mapping, pixel verifier, plan structure, sprites,
compositing and the B1 repaint are the v1 code, imported unchanged.

Open ADR 0012 challenge, NOT solved here: in v1 the 4B observer answered
foreground absent in all 16 non-abstained B1 cases. The B1 repaint may swamp
the foreground signal. v2 keeps the same repaint method on purpose, so a
later test can address that question separately.

Also inherited: the repaint skips pixels that were sprite in the early image,
so in F1B1 the vacated area still shows the old background as a sprite-shaped
patch. That is a visible cue unique to F1B1.
"""

from __future__ import annotations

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
ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-factorial-heldout-v2-draft'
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
CHECK = V1.CHECK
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
    """A private v1 module instance whose only change is the phase source.

    Tiling, compositing and the B1 repaint therefore stay v1 code. Other
    loads of the v1 generator, including V1 above, are not affected.
    """
    module = _load('prepare_stage_a_factorial_heldout.py')
    module.phase_for = lambda seed, tile_index, _tile_mode: (seed, tile_index)
    module.paint_background = lambda name, phase: paint_background(
        name, *phase_xy(*phase, name))
    return module


RENDER = _v2_renderer()


def render_case(params):
    return RENDER.render_case(params)


def load_v1_records():
    """Frozen v1 PNG hashes and cells, read-only and pinned by file hash."""
    data = V1_FREEZE.read_bytes()
    if V1.sha256_bytes(data) != V1_FREEZE_SHA256:
        raise RuntimeError('v1 freeze file changed')
    freeze = json.loads(data)
    hashes = freeze['blind_snapshot_png_sha256']
    return [
        {
            'case_id': case['opaque_id'],
            'cell': case['cell'],
            'early': hashes[f"{case['opaque_id']}/early.png"],
            'late': hashes[f"{case['opaque_id']}/late.png"],
        }
        for case in freeze['cases']
    ]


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
                'early': V1.sha256_bytes(png['early']),
                'late': V1.sha256_bytes(png['late']),
            }
            reasons = dedupe_violations(records + [record], forbidden)
            if not reasons:
                report = CHECK.verify_case(early, late, current)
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
            'early': V1.sha256_bytes((snapshot_dir / opaque / 'early.png').read_bytes()),
            'late': V1.sha256_bytes((snapshot_dir / opaque / 'late.png').read_bytes()),
        }
        for opaque, internal_id in assignment.items()
    ]


def nearest_early_pairs(produced):
    """Changed-pixel fraction for early pairs with equal sprites and background."""
    pairs = []
    for index, first in enumerate(produced):
        for second in produced[index + 1:]:
            keys = [(item['params']['sprite_ids'], item['params']['early_background'])
                    for item in (first, second)]
            if keys[0] != keys[1]:
                continue
            red, green, blue = ImageChops.difference(
                first['early'], second['early']).split()
            peak = ImageChops.lighter(ImageChops.lighter(red, green), blue)
            total = peak.size[0] * peak.size[1]
            pairs.append({
                'cases': [first['params']['internal_id'], second['params']['internal_id']],
                'sprite_id': first['params']['sprite_id'],
                'early_background': keys[0][1],
                'changed_pixel_fraction': (total - peak.histogram()[0]) / total,
            })
    return sorted(pairs, key=lambda item: item['changed_pixel_fraction'])


def generate(stage: Path = STAGE, master_seed: int = MASTER_SEED,
             permutation_seed: int = PERMUTATION_SEED):
    V1.require_pillow()
    if not stage.parent.is_dir():
        raise FileNotFoundError(stage.parent)
    if stage.exists():
        raise FileExistsError(stage)
    v1_records = load_v1_records()
    forbidden = {record[side] for record in v1_records for side in ('early', 'late')}
    # Hash the mapping from its source bytes before any image is rendered.
    mapping_bytes = V1.MAPPING_PATH.read_bytes()
    mapping_sha = V1.sha256_bytes(mapping_bytes)
    private = stage / 'private'
    private.mkdir(parents=True, mode=0o700)
    os.chmod(stage, 0o700)
    (private / 'mapping.py').write_bytes(mapping_bytes)
    (private / 'mapping.sha256').write_text(mapping_sha + '\n')
    plan = V1.build_plan(master_seed)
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
    summary = generate()
    summary['nearest_early_pairs'] = summary['nearest_early_pairs'][:3]
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    sys.exit(main())

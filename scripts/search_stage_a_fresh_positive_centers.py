#!/usr/bin/env python3
"""Rank bounded, unexposed local 360 centers without retaining decoded video."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tomllib


ROOT = Path('/Volumes/T7/aegis-360-items')
REPO = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/stage-a-fresh-positive-search-v1'
SOURCE = ROOT / 'benchmarks/originals'
INPUTS = {
    'skiing_may_2019_360': (SOURCE / 'skiing_may_2019_360.webm', ((1.0, 69.5), (550.5, 615.0))),
    'gaudeamus_igitur_360': (SOURCE / 'gaudeamus_igitur_360.ogv', ((1.0, 127.0),)),
    'hundra_knektars_forum_vulgaris_360': (SOURCE / 'hundra_knektars_forum_vulgaris_360.webm', ((1.0, 226.0),)),
}
WIDTH, HEIGHT, FPS = 160, 80, 2


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def scan(path: Path, start: float, end: float) -> list[dict]:
    command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
               '-threads', '2', '-i', str(path), '-ss', str(start),
               '-t', str(end - start), '-vf',
               f'fps={FPS},scale={WIDTH}:{HEIGHT}:flags=area,format=gray',
               '-an', '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
    process = subprocess.Popen(command, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
    assert process.stdout is not None
    prior = None
    rows = []
    count = 0
    size = WIDTH * HEIGHT
    while True:
        frame = process.stdout.read(size)
        if not frame:
            break
        if len(frame) != size:
            process.kill()
            raise SystemExit('short raw frame')
        if prior is not None:
            score = sum(abs(a - b) for a, b in zip(frame, prior, strict=True)) / size
            time = start + count / FPS
            rows.append({'center_seconds': time, 'mean_abs_luma_change': round(score, 6)})
        prior = frame
        count += 1
    error = process.stderr.read()
    if process.wait(timeout=30) or error:
        raise SystemExit(f'FFmpeg scan failed: {error[:200]!r}')
    if count < 2:
        raise SystemExit('window too short')
    return rows


def main() -> None:
    if OUT.exists():
        raise SystemExit('search output exists; inspect before rerun')
    assets = tomllib.loads((REPO / 'benchmarks/manifest.toml').read_text())
    expected = {item['id']: item['sha256'] for item in assets['asset']}
    before = {name: sha(path) for name, (path, _) in INPUTS.items()}
    if any(before[name] != expected[name] for name in INPUTS):
        raise SystemExit('benchmark source hash mismatch')
    result = {}
    for name, (path, windows) in INPUTS.items():
        ranked = [dict(source_id=name, **row)
                  for start, end in windows for row in scan(path, start, end)]
        ranked.sort(key=lambda row: (-row['mean_abs_luma_change'], row['center_seconds']))
        selected = []
        for row in ranked:
            if all(abs(row['center_seconds'] - old['center_seconds']) >= 2.0
                   for old in selected):
                selected.append(row)
            if len(selected) == 3:
                break
        if len(selected) != 3:
            raise SystemExit(f'insufficient centers: {name}')
        result[name] = {'windows': windows, 'decoded_pair_scores': len(ranked),
                        'selected': selected}
    if {name: sha(path) for name, (path, _) in INPUTS.items()} != before:
        raise SystemExit('source changed during scan')
    OUT.mkdir(parents=True)
    payload = {'schema_version': 'aegis360.stage-a-fresh-positive-search.v1',
               'sampling': f'ffmpeg-fps-{FPS}-gray-{WIDTH}x{HEIGHT}-mean-absolute-adjacent',
               'source_sha256': before, 'results': result}
    (OUT / 'hidden-search-key.json').write_text(json.dumps(payload, indent=2, sort_keys=True))
    print(json.dumps({'source_count': len(INPUTS), 'selected_per_source': 3,
                      'hidden_key_sha256': sha(OUT / 'hidden-search-key.json')},
                     sort_keys=True))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Render bounded ERP/cardinal samples for manual projection validation."""

import hashlib
from pathlib import Path
import subprocess
from PIL import Image


SOURCE = Path('/Volumes/T7/aegis-360-items/media/stage-a-rs25-fresh-positive-v1/rs25-original.webm')
OUT = Path('/Volumes/T7/aegis-360-items/build/stage-a-rs25-fresh-positive-v1/projection-check')
EXPECTED = 'ec875613798a38e9f8fdca022711d418c848e6f9c7c3ebd0003940866714a6d1'


def main() -> None:
    if OUT.exists():
        raise SystemExit('projection output exists')
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit('source mismatch')
    OUT.mkdir(parents=True)
    filters = ['[0:v:0]split=4[a][b][c][d]']
    for i, (tag, yaw) in enumerate(zip('abcd', (0, 90, 180, -90))):
        filters.append(f'[{tag}]v360=input=equirect:output=flat:w=320:h=180:yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    filters += ['[v0][v1]hstack=inputs=2[top]', '[v2][v3]hstack=inputs=2[bottom]',
                '[top][bottom]vstack=inputs=2[out]']
    for t in (5, 75, 140):
        for kind in ('erp', 'cardinal'):
            path = OUT / f'{t:03d}-{kind}.png'
            cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
                   '-ss', str(t), '-i', str(SOURCE)]
            if kind == 'erp':
                cmd += ['-vf', 'scale=640:320:flags=area']
            else:
                cmd += ['-filter_complex', ';'.join(filters), '-map', '[out]']
            cmd += ['-frames:v', '1', str(path)]
            subprocess.run(cmd, check=True, timeout=90)
            with Image.open(path) as im:
                assert im.size == ((640, 320) if kind == 'erp' else (640, 360))
    print(str(OUT))


if __name__ == '__main__':
    main()

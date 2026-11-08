#!/usr/bin/env python3
"""Stream a 1-fps low-resolution ERP timeline into bounded contact sheets."""

import hashlib
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw


SOURCE = Path('/Volumes/T7/aegis-360-items/media/stage-a-goes-fresh-semantic-v1/goes-original.webm')
OUT = Path('/Volumes/T7/aegis-360-items/build/stage-a-goes-fresh-semantic-v1/timeline')
EXPECTED = '7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da'


def main() -> None:
    if OUT.exists():
        raise SystemExit('timeline exists')
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit('source mismatch')
    OUT.mkdir(parents=True)
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
           '-threads', '2', '-i', str(SOURCE), '-vf',
           'fps=1,scale=160:80:flags=area,format=rgb24', '-an',
           '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdout and proc.stderr
    count = 0
    sheet = None
    draw = None
    while True:
        frame = proc.stdout.read(160*80*3)
        if not frame:
            break
        if len(frame) != 160*80*3:
            proc.kill()
            raise SystemExit('short frame')
        slot = count % 50
        if slot == 0:
            sheet = Image.new('RGB', (1600, 500), 'white')
            draw = ImageDraw.Draw(sheet)
        assert sheet is not None and draw is not None
        image = Image.frombytes('RGB', (160, 80), frame)
        x, y = slot % 10 * 160, slot // 10 * 100
        sheet.paste(image, (x, y))
        draw.text((x+5, y+80), str(count), fill='black')
        count += 1
        if slot == 49:
            sheet.save(OUT / f'{(count-1)//50:02d}.png')
    if count % 50:
        assert sheet is not None
        sheet.save(OUT / f'{count//50:02d}.png')
    error = proc.stderr.read()
    if proc.wait(timeout=30) or error:
        raise SystemExit(f'ffmpeg error {error[:200]!r}')
    print('frames', count)


if __name__ == '__main__':
    main()

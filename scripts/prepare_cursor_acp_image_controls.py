#!/usr/bin/env python3
"""Prepare two synthetic ACP image controls and one unchanged real packet."""

import hashlib
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-cursor-acp-direct-images-v2')
LCS = Path('/Volumes/T7/aegis-360-items/build/stage-a-lcs15-event-search-v1/snapshot')
PROMPT = ('Review four silent 2x2 cardinal-view images in order: early_near=-5s, '
          'before=-0.25s, after=+0.25s, late_near=+5s. Judge from before/after '
          'whether a discrete center story_change is supported, refuted, or '
          'unassessable. Ordinary continuous motion is not a discrete event. '
          'Use early/late only as context. Answer as JSON with status, visual '
          'evidence, and uncertainty. Do not call tools, search files, run code, '
          'or infer audio or unsampled frames.')


def image(kind: str, offset: int) -> Image.Image:
    im = Image.new('RGB', (640, 360), '#d7e9f8')
    d = ImageDraw.Draw(im)
    if kind == 'changed':
        for x in (0, 320):
            for y in (0, 180):
                if offset <= 0:
                    d.rectangle((x, y, x+319, y+179), fill='#c9a789')
                    d.rectangle((x+25, y+25, x+110, y+125), fill='#674433')
                    d.rectangle((x+145, y+105, x+285, y+175), fill='#514b48')
                    d.ellipse((x+195, y+65, x+225, y+95), fill='#f2c596')
                else:
                    d.rectangle((x, y, x+319, y+179), fill='#6fb9df')
                    d.polygon((x, y+145, x+110, y+35, x+220, y+145), fill='#536a70')
                    d.polygon((x+125, y+150, x+235, y+40, x+319, y+150), fill='#83909a')
                    d.rectangle((x, y+145, x+319, y+179), fill='#4d8a4c')
        return im
    for x in (0, 320):
        for y in (0, 180):
            d.rectangle((x, y+95, x+319, y+179), fill='#7da66a')
            d.rectangle((x+18, y+48, x+100, y+120), fill='#965e40')
            d.polygon((x+12, y+48, x+59, y+15, x+106, y+48), fill='#463c38')
            if kind == 'static':
                d.ellipse((x+175+offset, y+110, x+200+offset, y+135), fill='#d32f2f')
    return im


def freeze(name: str, files: list[Path], prompt: str) -> None:
    names = ['early_near', 'before', 'after', 'late_near']
    entries = []
    for label, path in zip(names, files):
        b = path.read_bytes()
        entries.append({'label': label, 'path': str(path), 'bytes': len(b),
                        'sha256': hashlib.sha256(b).hexdigest()})
    request = {'schema': 'aegis360.cursor-acp-direct-images.v1',
               'account': review_account(),
               'model': 'grok-4.7[context=256k,reasoning_effort=high,fast=true]',
               'tool_policy': 'ask mode; reject every permission request; no client terminal or filesystem',
               'prompt': prompt, 'images': entries,
               'run_name': name + '-run-v1', 'batch': 'one request, no retry'}
    digest = hashlib.sha256(json.dumps(request, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    (ROOT / (name + '-manifest.json')).write_text(json.dumps({
        'request': request, 'request_sha256': digest}, sort_keys=True, indent=2) + '\n')
    print(name, digest)


def main() -> None:
    if ROOT.exists():
        raise SystemExit('control root exists')
    ROOT.mkdir(parents=True)
    for name in ('static', 'changed'):
        folder = ROOT / name
        folder.mkdir()
        files = []
        for label, offset in zip(('early_near', 'before', 'after', 'late_near'),
                                 (-8, 0, 1, 9)):
            path = folder / (label + '.png')
            image(name, offset).save(path)
            files.append(path)
        freeze(name, files, PROMPT)
    freeze('lcs15', [LCS / ('case-01-' + label + '.png') for label in
                     ('early_near', 'before', 'after', 'late_near')], PROMPT)


if __name__ == '__main__':
    main()

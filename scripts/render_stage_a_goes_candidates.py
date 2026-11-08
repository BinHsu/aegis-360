#!/usr/bin/env python3
"""Freeze and render five predeclared GOES-S scene peaks as cardinal packets."""

import hashlib
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-goes-fresh-semantic-v1')
SOURCE = Path('/Volumes/T7/aegis-360-items/media/stage-a-goes-fresh-semantic-v1/goes-original.webm')
SHA = '7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da'
OFFSETS = [(-5, 'early_near'), (-0.25, 'before'), (0.25, 'after'), (5, 'late_near')]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    snap = ROOT / 'snapshot'
    qa = ROOT / 'qa'
    keypath = ROOT / 'hidden-key.json'
    if snap.exists() or qa.exists() or keypath.exists():
        raise SystemExit('candidate output exists')
    if digest(SOURCE) != SHA:
        raise SystemExit('source changed')
    events = json.loads((ROOT / 'scene-events.json').read_text())
    if events['source_sha256'] != SHA:
        raise SystemExit('scene scan source mismatch')
    ranked = sorted((e for e in events['events'] if 5 <= e['timestamp_seconds'] <= 179.1),
                    key=lambda e: (-e['scene_score'], e['timestamp_seconds']))
    selected = []
    for event in ranked:
        if all(abs(event['timestamp_seconds'] - x['timestamp_seconds']) >= 2 for x in selected):
            selected.append(event)
        if len(selected) == 5:
            break
    if not selected:
        raise SystemExit('no eligible peaks')
    key = {'source_sha256': SHA, 'selection': 'up to 5 score, >=2s apart, excluding <5 and >179.1; detector yielded only 3',
           'selected': [{'case_id': f'case-{i:02d}', **e} for i, e in enumerate(selected, 1)]}
    keypath.write_text(json.dumps(key, indent=2, sort_keys=True) + '\n')
    snap.mkdir()
    qa.mkdir()
    filters = ['[0:v:0]split=4[a][b][c][d]']
    for i, (tag, yaw) in enumerate(zip('abcd', (0, 90, 180, -90))):
        filters.append(f'[{tag}]v360=input=equirect:output=flat:w=320:h=180:yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    filters += ['[v0][v1]hstack=inputs=2[top]', '[v2][v3]hstack=inputs=2[bottom]',
                '[top][bottom]vstack=inputs=2[out]']
    for case in key['selected']:
        sheet = Image.new('RGB', (1280, 720))
        draw = ImageDraw.Draw(sheet)
        for i, (offset, label) in enumerate(OFFSETS):
            path = snap / f'{case["case_id"]}-{label}.png'
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
                '-ss', f'{case["timestamp_seconds"]+offset:.3f}', '-i', str(SOURCE),
                '-filter_complex', ';'.join(filters), '-map', '[out]',
                '-frames:v', '1', str(path)], check=True, timeout=90)
            with Image.open(path) as im:
                if im.format != 'PNG' or im.mode != 'RGB' or im.size != (640, 360):
                    raise SystemExit('image shape mismatch')
                sheet.paste(im, ((i%2)*640, (i//2)*360))
            draw.text(((i%2)*640+8, (i//2)*360+8), label, fill='yellow',
                      stroke_width=2, stroke_fill='black')
            path.chmod(0o444)
        sheet.save(qa / f'{case["case_id"]}.png')
    if digest(SOURCE) != SHA:
        raise SystemExit('source changed after render')
    manifest = {'source_sha256': SHA,
                'files': [{'name': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)}
                          for p in sorted(snap.iterdir())]}
    (ROOT / 'snapshot-manifest.json').write_text(json.dumps(manifest, indent=2,
                                                          sort_keys=True) + '\n')
    print(json.dumps({'centers': [x['timestamp_seconds'] for x in key['selected']],
                      'key_sha256': digest(keypath),
                      'snapshot_manifest_sha256': digest(ROOT / 'snapshot-manifest.json')}))


if __name__ == '__main__':
    main()

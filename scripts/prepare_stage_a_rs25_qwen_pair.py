#!/usr/bin/env python3
"""Freeze the independently reviewed RS-25 cut as a six-row Qwen bundle."""

import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from PIL import Image


ROOT = Path('/Volumes/T7/aegis-360-items')
SOURCE = ROOT / 'media/stage-a-rs25-fresh-positive-v1/rs25-original.webm'
SEARCH = ROOT / 'build/stage-a-rs25-fresh-positive-v1'
OUT = ROOT / 'build/stage-a-rs25-qwen-input-v1/case-02'
BASE = ROOT / 'build/stage-a-qwen-narrow-pilot-input-v1/case-03/request.json'
SOURCE_SHA = 'ec875613798a38e9f8fdca022711d418c848e6f9c7c3ebd0003940866714a6d1'
KEY_SHA = 'b918eaf0c06c6e585a326427f3f85607fd6ac6d6c5b0214cf20f25a9da44872d'
ASSESS_SHA = '3c1a61992dd3f489d4cc66f0df76fab8028702231385dc5ac198f36b8edf5a32'
PACKET = 'packet-92500000000000000000'
OFFSETS = [(-15, 'early_far'), (-5, 'early_near'), (-0.25, 'before'),
           (0.25, 'after'), (5, 'late_near'), (15, 'late_far')]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit('bundle exists')
    if sha(SOURCE) != SOURCE_SHA or sha(SEARCH / 'hidden-key.json') != KEY_SHA:
        raise SystemExit('source/key changed')
    if sha(SEARCH / 'local-assessment.json') != ASSESS_SHA:
        raise SystemExit('local assessment changed')
    grok = json.loads((SEARCH / 'case-02-grok-run-v1/result.json').read_text())
    if grok['state'] != 'complete' or grok['tool_seen'] or '"status": "supported"' not in grok['response_text']:
        raise SystemExit('independent review not supported')
    selected = json.loads((SEARCH / 'hidden-key.json').read_text())['selected']
    center = next(x['timestamp_seconds'] for x in selected if x['case_id'] == 'case-02')
    if center != 97.2:
        raise SystemExit('center changed')
    bundle = OUT / 'bundle' / 'media' / PACKET
    bundle.mkdir(parents=True)
    filters = ['[0:v:0]split=4[a][b][c][d]']
    for i, (tag, yaw) in enumerate(zip('abcd', (0, 90, 180, -90))):
        filters.append(f'[{tag}]v360=input=equirect:output=flat:w=320:h=180:yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    filters += ['[v0][v1]hstack=inputs=2[top]', '[v2][v3]hstack=inputs=2[bottom]',
                '[top][bottom]vstack=inputs=2[out]']
    hashes = []
    for i, (offset, label) in enumerate(OFFSETS, 1):
        dest = bundle / f'row-{i:02d}.png'
        if label in ('early_far', 'late_far'):
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
                '-ss', f'{center+offset:.3f}', '-i', str(SOURCE),
                '-filter_complex', ';'.join(filters), '-map', '[out]',
                '-frames:v', '1', str(dest)], check=True, timeout=90)
        else:
            original = SEARCH / 'snapshot' / f'case-02-{label}.png'
            shutil.copyfile(original, dest)
        with Image.open(dest) as im:
            if im.format != 'PNG' or im.mode != 'RGB' or im.size != (640, 360):
                raise SystemExit('image shape mismatch')
        hashes.append(sha(dest))
        dest.chmod(0o444)
    request = copy.deepcopy(json.loads(BASE.read_text()))
    request['packet_id'] = PACKET
    request['projection']['packet_id'] = PACKET
    for i, row in enumerate(request['projection']['rows'], 1):
        row['media_ref'] = f'media/{PACKET}/row-{i:02d}.png'
    for i, row in enumerate(request['media'], 1):
        row['media_ref'] = f'media/{PACKET}/row-{i:02d}.png'
        row['path'] = row['media_ref']
    (OUT / 'request.json').write_text(json.dumps(request, sort_keys=True,
                                                  separators=(',', ':')))
    (OUT / 'result.json').write_text(json.dumps({'state': 'pass',
        'image_sha256s': hashes, 'source_sha256': SOURCE_SHA,
        'grok_result_sha256': sha(SEARCH / 'case-02-grok-run-v1/result.json')},
        sort_keys=True, indent=2) + '\n')
    if sha(SOURCE) != SOURCE_SHA:
        raise SystemExit('source changed after render')
    print(json.dumps({'bundle': str(OUT), 'image_sha256s': hashes,
                      'request_sha256': sha(OUT / 'request.json'),
                      'result_sha256': sha(OUT / 'result.json')}, sort_keys=True))


if __name__ == '__main__':
    main()

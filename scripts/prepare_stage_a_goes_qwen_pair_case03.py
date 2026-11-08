#!/usr/bin/env python3
"""Freeze the GOES-S cut at the native adapter's required 960x540 size."""

import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from PIL import Image


ROOT = Path('/Volumes/T7/aegis-360-items')
SOURCE = ROOT / 'media/stage-a-goes-fresh-semantic-v1/goes-original.webm'
SEARCH = ROOT / 'build/stage-a-goes-fresh-semantic-v1'
OUT = ROOT / 'build/stage-a-goes-qwen-input-v1/case-03'
BASE = ROOT / 'build/stage-a-qwen-narrow-pilot-input-v1/case-03/request.json'
SOURCE_SHA = '7abd99f5dc406e0edd5e2855e5d32e43896b33fe990981694b87e321be5e99da'
KEY_SHA = 'c75343192bfa8116169e4949410e857f7fa81bbeada8b94edfa17657350b40b7'
ASSESS_SHA = 'c929bfff3d54ad36a983b08b3eb37e9bd5af6910fd4cfc1344b2900fb13f3ebe'
PACKET = 'packet-92500000000000000081'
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
    grok = json.loads((SEARCH / 'case-03-grok-run-v1/result.json').read_text())
    if grok['state'] != 'complete' or grok['tool_seen'] or '"status":"changed"' not in grok['response_text']:
        raise SystemExit('independent review not changed')
    selected = json.loads((SEARCH / 'hidden-key.json').read_text())['selected']
    center = next(x['timestamp_seconds'] for x in selected if x['case_id'] == 'case-03')
    if center != 80.9:
        raise SystemExit('center changed')
    bundle = OUT / 'bundle' / 'media' / PACKET
    bundle.mkdir(parents=True)
    filters = ['[0:v:0]split=4[a][b][c][d]']
    for i, (tag, yaw) in enumerate(zip('abcd', (0, 90, 180, -90))):
        filters.append(f'[{tag}]v360=input=equirect:output=flat:w=480:h=270:yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    filters += ['[v0][v1]hstack=inputs=2[top]', '[v2][v3]hstack=inputs=2[bottom]',
                '[top][bottom]vstack=inputs=2[out]']
    hashes = []
    for i, (offset, label) in enumerate(OFFSETS, 1):
        dest = bundle / f'row-{i:02d}.png'
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
            '-ss', f'{center+offset:.3f}', '-i', str(SOURCE),
            '-filter_complex', ';'.join(filters), '-map', '[out]',
            '-frames:v', '1', str(dest)], check=True, timeout=90)
        with Image.open(dest) as im:
            if im.format != 'PNG' or im.mode != 'RGB' or im.size != (960, 540):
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
        'grok_result_sha256': sha(SEARCH / 'case-03-grok-run-v1/result.json')},
        sort_keys=True, indent=2) + '\n')
    if sha(SOURCE) != SOURCE_SHA:
        raise SystemExit('source changed after render')
    print(json.dumps({'bundle': str(OUT), 'image_sha256s': hashes,
                      'request_sha256': sha(OUT / 'request.json'),
                      'result_sha256': sha(OUT / 'result.json')}, sort_keys=True))


if __name__ == '__main__':
    main()

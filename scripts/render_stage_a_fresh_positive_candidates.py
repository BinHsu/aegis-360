#!/usr/bin/env python3
"""Render only nine frozen candidate center/context packets on T7."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tomllib

from PIL import Image, ImageDraw


ROOT = Path('/Volumes/T7/aegis-360-items')
REPO = Path(__file__).resolve().parents[1]
SEARCH = ROOT / 'build/stage-a-fresh-positive-search-v1'
SNAPSHOT = SEARCH / 'snapshot'
QA = SEARCH / 'qa'
SOURCE = {
    'skiing_may_2019_360': ROOT / 'benchmarks/originals/skiing_may_2019_360.webm',
    'gaudeamus_igitur_360': ROOT / 'benchmarks/originals/gaudeamus_igitur_360.ogv',
    'hundra_knektars_forum_vulgaris_360': ROOT / 'benchmarks/originals/hundra_knektars_forum_vulgaris_360.webm',
}
ORDER = ('skiing_may_2019_360', 'gaudeamus_igitur_360',
         'hundra_knektars_forum_vulgaris_360')
OFFSETS = ((-5.0, 'early_near'), (-0.25, 'before'),
           (0.25, 'after'), (5.0, 'late_near'))


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    if SNAPSHOT.exists() or QA.exists():
        raise SystemExit('render output exists; inspect before rerun')
    key = json.loads((SEARCH / 'hidden-search-key.json').read_text())
    benchmark = tomllib.loads((REPO / 'benchmarks/manifest.toml').read_text())
    assets = {x['id']: x for x in benchmark['asset']}
    for name, path in SOURCE.items():
        if sha(path) != key['source_sha256'][name] or sha(path) != assets[name]['sha256']:
            raise SystemExit(f'source hash mismatch: {name}')
    cases = []
    for index in range(3):
        for name in ORDER:
            row = key['results'][name]['selected'][index]
            cases.append({'case_id': f'case-{len(cases)+1:02d}',
                          'source_id': name,
                          'center_seconds': row['center_seconds'],
                          'mean_abs_luma_change': row['mean_abs_luma_change']})
    SNAPSHOT.mkdir()
    QA.mkdir()
    ff = ['[0:v:0]split=4[a][b][c][d]']
    for index, (tag, yaw) in enumerate(zip('abcd', (0, 90, 180, -90), strict=True)):
        ff.append(f'[{tag}]v360=input=equirect:output=flat:w=320:h=180:'
                  f'yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{index}]')
    ff.extend(['[v0][v1]hstack=inputs=2[top]',
               '[v2][v3]hstack=inputs=2[bottom]',
               '[top][bottom]vstack=inputs=2[out]'])
    for case in cases:
        print('rendering', case['case_id'], flush=True)
        sheet = Image.new('RGB', (1280, 720))
        draw = ImageDraw.Draw(sheet)
        for index, (offset, label) in enumerate(OFFSETS):
            path = SNAPSHOT / f"{case['case_id']}-{label}.png"
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error',
                            '-nostdin', '-ss', f"{case['center_seconds']+offset:.3f}",
                            '-i', str(SOURCE[case['source_id']]),
                            '-filter_complex', ';'.join(ff), '-map', '[out]',
                            '-frames:v', '1', str(path)], check=True, timeout=60)
            with Image.open(path) as image:
                if image.size != (640, 360) or image.format != 'PNG':
                    raise SystemExit('render shape mismatch')
                sheet.paste(image.convert('RGB'), ((index % 2) * 640,
                                                   (index // 2) * 360))
            draw.text(((index % 2) * 640 + 8, (index // 2) * 360 + 8),
                      label, fill='yellow', stroke_width=2, stroke_fill='black')
            path.chmod(0o444)
        sheet.save(QA / f"{case['case_id']}.png")
    for name, path in SOURCE.items():
        if sha(path) != key['source_sha256'][name]:
            raise SystemExit(f'source changed during rendering: {name}')
    prompt = ('Review nine anonymous 360-video center cases from sampled silent frames. '
              'Each case has early_near (-5s), before (-0.25s), after (+0.25s), '
              'and late_near (+5s) 2x2 cardinal-view images at 110-degree FOV. '
              'Inspect every image. Decide from before/after first whether a '
              'discrete center event is supported, refuted, or unassessable. '
              'Classify story_change, capture_artifact, no_semantic_change, or '
              'abstain, with specific visual evidence and uncertainty. Do not '
              'use the context images to invent an exact center event. Return '
              'one JSON entry per case. No audio or complete-frame coverage.')
    (SNAPSHOT / 'prompt.txt').write_text(prompt)
    (SNAPSHOT / 'prompt.txt').chmod(0o444)
    (SNAPSHOT / 'ATTRIBUTION.txt').write_text('\n'.join(
        assets[name]['attribution'] + ' ' + assets[name]['license_url']
        for name in ORDER) + '\n')
    (SNAPSHOT / 'ATTRIBUTION.txt').chmod(0o444)
    files = [{'name': path.name, 'sha256': sha(path), 'bytes': path.stat().st_size}
             for path in sorted(SNAPSHOT.iterdir())]
    (SEARCH / 'candidate-key.json').write_text(json.dumps({'cases': cases},
                                                       indent=2, sort_keys=True))
    (SEARCH / 'snapshot-manifest.json').write_text(json.dumps({
        'schema_version': 'aegis360.stage-a-fresh-positive-candidate-snapshot.v1',
        'files': files}, indent=2, sort_keys=True))
    print(json.dumps({'cases': len(cases), 'images': len(files)-2,
                      'bytes': sum(x['bytes'] for x in files),
                      'manifest_sha256': sha(SEARCH / 'snapshot-manifest.json')},
                     sort_keys=True))


if __name__ == '__main__':
    main()

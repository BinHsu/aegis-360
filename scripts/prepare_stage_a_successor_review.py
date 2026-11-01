#!/usr/bin/env python3
"""Freeze and render six blinded, local Stage A center-review cases."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tomllib


ROOT = Path('/Volumes/T7/aegis-360-items')
REPO = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/stage-a-successor-review-v1'
SNAPSHOT = OUT / 'snapshot'
MEDIA = ROOT / 'benchmarks/originals'
SOURCES = {
    'old_ghost_road_360': MEDIA / 'old_ghost_road_360.webm',
    'skiing_may_2019_360': MEDIA / 'skiing_may_2019_360.webm',
    'bellpuig_onboard_360': MEDIA / 'bellpuig_onboard_360.webm',
}
CASES = [
    ('case-01', 'bellpuig_onboard_360', 90.0, 'control'),
    ('case-02', 'skiing_may_2019_360', 445.0, 'control'),
    ('case-03', 'old_ghost_road_360', 95.6, 'signal'),
    ('case-04', 'bellpuig_onboard_360', 210.0, 'control'),
    ('case-05', 'old_ghost_road_360', 75.0, 'control'),
    ('case-06', 'skiing_may_2019_360', 145.0, 'control'),
]
OFFSETS = [(-15.0, 'early_far'), (-5.0, 'early_near'),
           (-0.25, 'before'), (0.25, 'after'),
           (5.0, 'late_near'), (15.0, 'late_far')]
EXPOSED = {
    'old_ghost_road_360': (43.1, 132.4, 205.6),
    'skiing_may_2019_360': (100.0, 200.0, 297.0, 327.25, 386.5),
    'bellpuig_onboard_360': (),
}


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    if OUT.exists() and (not SNAPSHOT.is_dir() or any(SNAPSHOT.iterdir())
                         or (OUT / 'hidden-key.json').exists()):
        raise SystemExit('review set exists; inspect before another preparation')
    benchmark = tomllib.loads((REPO / 'benchmarks/manifest.toml').read_text())
    expected = {item['id']: item['sha256'] for item in benchmark['asset']}
    for source_id, path in SOURCES.items():
        if not path.is_file() or sha(path) != expected[source_id]:
            raise SystemExit(f'source hash mismatch: {source_id}')
    for case_id, source_id, center, _ in CASES:
        if EXPOSED[source_id] and min(abs(center - old) for old in EXPOSED[source_id]) <= 30:
            raise SystemExit(f'exposed neighborhood: {case_id}')
    # The Old Ghost Road signal is from the published high-recall timeline;
    # 84.6 s is already labeled in the repository, so the next highest
    # eligible/unlabeled published candidate is 95.6 s.
    signal = REPO / 'benchmarks/scene-story-labels/old-ghost-road-event-0008-agent-v1.json'
    assert signal.is_file()
    candidates = json.loads((ROOT / 'outputs/scene-change-candidates/'
                             'old-ghost-road-v4-10fps-high-recall.json').read_text())['candidates']
    already_labeled_old = {53.0, 84.6, 157.5, 163.5, 222.0}
    eligible = [item for item in candidates
                if min(abs(item['timestamp_seconds'] - old)
                       for old in EXPOSED['old_ghost_road_360']) > 30
                and item['timestamp_seconds'] not in already_labeled_old]
    assert sorted(eligible, key=lambda item: (-item['scene_score'], item['timestamp_seconds']))[0]['timestamp_seconds'] == 95.6
    assert 75.0 in [15.0 + 60.0 * k for k in range(4)]
    assert all(x in [25.0 + 60.0 * k for k in range(10)] for x in (145.0, 445.0))
    assert all(x in [30.0 + 60.0 * k for k in range(5)] for x in (90.0, 210.0))
    assert [(x[0], x[2]) for x in CASES] == [
        ('case-01', 90.0), ('case-02', 445.0), ('case-03', 95.6),
        ('case-04', 210.0), ('case-05', 75.0), ('case-06', 145.0)]
    SNAPSHOT.mkdir(parents=True, exist_ok=True)
    ffmpeg_filter = ['[0:v:0]split=4[a][b][c][d]']
    for i, (stream, yaw) in enumerate(zip('abcd', (0, 90, 180, -90), strict=True)):
        ffmpeg_filter.append(
            f'[{stream}]v360=input=equirect:output=flat:w=320:h=180:'
            f'yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    ffmpeg_filter += ['[v0][v1]hstack=inputs=2[top]',
                      '[v2][v3]hstack=inputs=2[bottom]',
                      '[top][bottom]vstack=inputs=2[out]']
    before_hashes = {source_id: sha(path) for source_id, path in SOURCES.items()}
    for case_id, source_id, center, _ in CASES:
        print('rendering', case_id, flush=True)
        for offset, label in OFFSETS:
            output = SNAPSHOT / f'{case_id}-{label}.png'
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin',
                            '-ss', f'{center + offset:.3f}', '-i', str(SOURCES[source_id]),
                            '-filter_complex', ';'.join(ffmpeg_filter),
                            '-map', '[out]', '-frames:v', '1', '-y', str(output)],
                           check=True, timeout=60)
            output.chmod(0o444)
    if before_hashes != {source_id: sha(path) for source_id, path in SOURCES.items()}:
        raise SystemExit('source changed during rendering')
    prompt = '''Review six anonymous 360-video center cases independently. Each case has six 2x2 cardinal-view PNGs in relative order: early_far (-15s), early_near (-5s), before (-0.25s), after (+0.25s), late_near (+5s), late_far (+15s). Each tile shows yaw 0/90/180/270 at 110-degree horizontal FOV. Do not use shell, browser, network, files outside this workspace, or previous conversations. Inspect all 36 images. For each case, decide first whether a discrete event at the center is supported, refuted, or unassessable from the before/after pair; then classify story_change, no_semantic_change, capture_artifact, or abstain. Give concrete before/after visual evidence and note if far frames show only broad progression. Do not infer an exact center event from far frames alone. Return JSON only with one entry per case, images_inspected, center_status, class, evidence, and uncertainty. If any image is unreadable, name it and abstain for that case. This is a sampled-frame visual review, not complete-frame or audio coverage.'''
    prompt_path = SNAPSHOT / 'prompt.txt'
    prompt_path.write_text(prompt)
    prompt_path.chmod(0o444)
    attribution = SNAPSHOT / 'ATTRIBUTION.txt'
    attribution.write_text('Source footage used to make these anonymous review images:\n' +
                           '\n'.join(item['attribution'] + ' ' + item['license_url']
                                     for item in benchmark['asset']
                                     if item['id'] in SOURCES) + '\n')
    attribution.chmod(0o444)
    files = [{'name': p.name, 'sha256': sha(p), 'bytes': p.stat().st_size}
             for p in sorted(SNAPSHOT.iterdir())]
    hidden = {'schema_version': 'aegis360.stage-a-successor-review-key.v1',
              'cases': [{'case_id': case_id, 'source_id': source_id,
                         'center_seconds': center, 'selection_role': role}
                        for case_id, source_id, center, role in CASES],
              'source_sha256': before_hashes,
              'excluded_centers_seconds': EXPOSED,
              'selection': 'published Old Ghost Road scene signal 95.6s; fixed source-specific control lattice; old six plus two already reviewed centers excluded ±30s'}
    (OUT / 'hidden-key.json').write_text(json.dumps(hidden, indent=2, sort_keys=True))
    (OUT / 'snapshot-manifest.json').write_text(json.dumps({
        'schema_version': 'aegis360.stage-a-successor-review-snapshot.v1',
        'representation': '36 sampled 2x2 PNGs and one frozen prompt; no complete video or audio',
        'files': files}, indent=2, sort_keys=True))
    print(json.dumps({'cases': len(CASES), 'images': len(files) - 1,
                      'bytes': sum(f['bytes'] for f in files),
                      'snapshot_manifest_sha256': sha(OUT / 'snapshot-manifest.json')},
                     sort_keys=True))


if __name__ == '__main__':
    main()

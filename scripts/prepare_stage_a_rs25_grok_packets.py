#!/usr/bin/env python3
"""Freeze local RS-25 labels and two independent direct-image requests."""

import hashlib
import json
import os
from pathlib import Path


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-rs25-fresh-positive-v1')
PROMPT = ('Review four anonymous silent 2x2 cardinal-view images at 110-degree '
          'FOV in order: early_near=-5s, before=-0.25s, after=+0.25s, '
          'late_near=+5s. Judge from before/after whether a discrete center '
          'story_change is supported, refuted, or unassessable. A substantive '
          'switch of scene or camera location counts, but ordinary continuous '
          'motion, changing smoke/light, title graphics, or mere lens water '
          'alone do not. Use early/late only as context. Return JSON with '
          'status, visual_evidence, and uncertainty. Do not call tools, search '
          'files, run code, or infer audio or unsampled frames.')


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    assessment = ROOT / 'local-assessment.json'
    if assessment.exists():
        raise SystemExit('assessment exists')
    labels = {
        'case-01': {'status': 'supported', 'reason': 'wet/obscured near-trench view switches to clear outdoor observer area with canopy and people'},
        'case-02': {'status': 'supported', 'reason': 'clear observer area switches to test-stand foreground with different near objects and water spots'},
        'case-03': {'status': 'unassessable', 'reason': 'clear test-stand view switches to wet obscured view; center story value cannot be distinguished from lens occlusion'},
        'case-04': {'status': 'refuted', 'reason': 'wet and clear views retain test-stand field and engine plume; lens state dominates'},
        'case-05': {'status': 'unassessable', 'reason': 'test-stand view becomes wet and obscured, with no reliable new story subject'},
    }
    assessment.write_text(json.dumps({'labels': labels, 'selection': 'local QA center pair first; before Grok or Qwen'},
                                     sort_keys=True, indent=2) + '\n')
    manifest = json.loads((ROOT / 'snapshot-manifest.json').read_text())
    expected = {x['name']: x for x in manifest['files']}
    for case in ('case-01', 'case-02'):
        entries = []
        for label in ('early_near', 'before', 'after', 'late_near'):
            name = f'{case}-{label}.png'
            path = ROOT / 'snapshot' / name
            item = expected[name]
            if path.stat().st_size != item['bytes'] or sha(path) != item['sha256']:
                raise SystemExit('snapshot changed')
            entries.append({'label': label, 'path': str(path),
                            'bytes': item['bytes'], 'sha256': item['sha256']})
        request = {'schema': 'aegis360.cursor-acp-direct-images.v1',
                   'account': review_account(),
                   'model': 'grok-4.7[context=256k,reasoning_effort=high,fast=true]',
                   'tool_policy': 'ask mode; reject every permission request; no client terminal or filesystem',
                   'prompt': PROMPT, 'images': entries,
                   'run_name': f'{case}-grok-run-v1', 'batch': 'one request, no retry'}
        digest = hashlib.sha256(json.dumps(request, sort_keys=True,
                            separators=(',', ':')).encode()).hexdigest()
        (ROOT / f'{case}-grok-manifest.json').write_text(json.dumps({
            'request': request, 'request_sha256': digest}, sort_keys=True, indent=2) + '\n')
        print(case, digest)
    print('assessment_sha256', sha(assessment))


if __name__ == '__main__':
    main()

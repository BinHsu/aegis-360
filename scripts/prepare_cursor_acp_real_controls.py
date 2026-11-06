#!/usr/bin/env python3
"""Freeze previously reviewed real positive and negative ACP controls."""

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


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-cursor-acp-real-controls-v1')
PROMPT = ('Review four silent 2x2 cardinal-view images in order: early_near=-5s, '
          'before=-0.25s, after=+0.25s, late_near=+5s. Judge from before/after '
          'whether a discrete center story_change is supported, refuted, or '
          'unassessable. Ordinary continuous motion is not a discrete event. '
          'Use early/late only as context. Answer as JSON with status, visual '
          'evidence, and uncertainty. Do not call tools, search files, run code, '
          'or infer audio or unsampled frames.')
CASES = {
    'real_negative': ('stage-a-crossview-holdout-v1', 'case-01'),
    'exposed_real_positive': ('stage-a-successor-review-v1', 'case-03'),
}


def main() -> None:
    if ROOT.exists():
        raise SystemExit('root exists')
    ROOT.mkdir(parents=True)
    for name, (folder, case) in CASES.items():
        source = Path('/Volumes/T7/aegis-360-items/build') / folder / 'snapshot'
        images = []
        for label in ('early_near', 'before', 'after', 'late_near'):
            path = source / f'{case}-{label}.png'
            data = path.read_bytes()
            images.append({'label': label, 'path': str(path), 'bytes': len(data),
                           'sha256': hashlib.sha256(data).hexdigest()})
        request = {'schema': 'aegis360.cursor-acp-direct-images.v1',
                   'account': review_account(),
                   'model': 'grok-4.7[context=256k,reasoning_effort=high,fast=true]',
                   'tool_policy': 'ask mode; reject every permission request; no client terminal or filesystem',
                   'prompt': PROMPT, 'images': images,
                   'run_name': name + '-run-v1', 'batch': 'one request, no retry'}
        digest = hashlib.sha256(json.dumps(request, sort_keys=True,
                            separators=(',', ':')).encode()).hexdigest()
        (ROOT / (name + '-manifest.json')).write_text(json.dumps({
            'request': request, 'request_sha256': digest}, sort_keys=True, indent=2) + '\n')
        print(name, digest)


if __name__ == '__main__':
    main()

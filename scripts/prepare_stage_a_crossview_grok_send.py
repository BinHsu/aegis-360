#!/usr/bin/env python3
"""Freeze one exact blinded 36-image Cursor/Grok review request on T7."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value
ROOT=Path('/Volumes/T7/aegis-360-items/build/stage-a-crossview-holdout-v1')
SNAP=ROOT/'snapshot'
AUTH=ROOT/'send-authorization.json'
ACCOUNT=review_account()
MODEL='grok-4.7-high'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    if AUTH.exists() or (ROOT/'run-v1').exists():raise SystemExit('send manifest or run exists')
    audit=json.loads((ROOT/'qa/audit.json').read_text())
    if audit['state']!='pass' or audit['png_count']!=36 or audit['file_count']!=38:
        raise SystemExit('snapshot audit failed')
    if sha(ROOT/'snapshot-manifest.json')!=audit['snapshot_manifest_sha256']:
        raise SystemExit('snapshot manifest changed')
    prior=json.loads((ROOT/'snapshot-manifest.json').read_text())
    files=prior['files']
    if len(files)!=38 or {r['name'] for r in files}!={p.name for p in SNAP.iterdir()}:
        raise SystemExit('snapshot file set changed')
    for row in files:
        p=SNAP/row['name']
        if not p.is_file() or p.is_symlink() or stat.S_IMODE(p.stat().st_mode)!=0o444 or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:
            raise SystemExit('snapshot file changed')
    prompt=(SNAP/'prompt.txt').read_text()
    manifest={'schema':'aegis360.cursor-stage-a-review-send.v1',
      'account':ACCOUNT,'model':MODEL,
      'destination':f'Cursor CLI service (endpoint URL not exposed by CLI), Google account {ACCOUNT}, xAI Grok 4.7 High via model route {MODEL}',
      'workspace':str(SNAP),'files':files,'prompt':prompt,
      'representation':'36 derived 2x2 cardinal PNGs from public benchmark footage, six anonymized new centers; attribution file included; no complete video/audio',
      'reviewer_hidden_key':'excluded from request; remains outside snapshot',
      'mode':'one --mode ask --sandbox enabled --trust request; read-only image tools; no shell, browser, web, MCP or outside-snapshot reads',
      'batch':'one request only; no retries or added files',
      'expected_effect':'outbound disclosure of exact 36 images, attribution and prompt to Cursor/Grok; no repository or media write by model',
      'cost_scope':'one Cursor Grok 4.7 High request; CLI exposes no exact price cap'}
    canonical=json.dumps(manifest,sort_keys=True,separators=(',',':')).encode()
    code=f'{secrets.randbelow(900)+100:03d}'
    AUTH.write_text(json.dumps({'code':code,'manifest':manifest,'manifest_sha256':hashlib.sha256(canonical).hexdigest()},sort_keys=True,indent=2))
    print(json.dumps({'state':'prepared','code':code,'manifest_sha256':hashlib.sha256(canonical).hexdigest(),
       'files':len(files),'pngs':36,'bytes':sum(r['bytes'] for r in files),'destination':manifest['destination']},sort_keys=True))
if __name__=='__main__':main()

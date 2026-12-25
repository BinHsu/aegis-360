#!/usr/bin/env python3
"""Send one authorized bounded eight-image factorial review through the logged-in Cursor ACP CLI."""

from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit('usage: run_stage_a_factorial_blind_review.py MANIFEST.json')
    path = Path(sys.argv[1]).resolve()
    spec = json.loads(path.read_text())
    canonical = json.dumps(spec['request'], sort_keys=True, separators=(',', ':')).encode()
    if hashlib.sha256(canonical).hexdigest() != spec['request_sha256']:
        raise SystemExit('request hash mismatch')
    req = spec['request']
    if req['model'] != 'grok-4.7[context=256k,reasoning_effort=high,fast=true]':
        raise SystemExit('model route changed')
    if req['account'] != review_account() or req['tool_policy'] != 'ask mode; reject every permission request; no client terminal or filesystem':
        raise SystemExit('account/tool policy changed')
    images = req['images']
    if len(images) != 8 or [x['label'] for x in images] != [f'case-{case}-{side}' for case in 'ABCD' for side in ('before','after')]:
        raise SystemExit('image order changed')
    for item in images:
        p = Path(item['path'])
        data = p.read_bytes()
        if len(data) != item['bytes'] or hashlib.sha256(data).hexdigest() != item['sha256'] or data[:8] != b'\x89PNG\r\n\x1a\n':
            raise SystemExit('image changed: ' + item['label'])
    approval = json.loads((path.parent / 'approval.json').read_text())
    destination = 'Cursor / ' + req['account'] + ' / ' + req['model']
    if approval['state'] != 'approved' or approval['request_sha256'] != spec['request_sha256'] or approval['destination'] != destination:
        raise SystemExit('exact request not approved')
    binding = hashlib.sha256((spec['request_sha256'] + '\n' + destination).encode()).hexdigest()
    if binding != approval['binding_sha256']:
        raise SystemExit('approval destination binding changed')
    for item in approval['files']:
        data = (path.parent / item['name']).read_bytes()
        if len(data) != item['bytes'] or hashlib.sha256(data).hexdigest() != item['sha256']:
            raise SystemExit('approved source snapshot changed')
    for key in ('CURSOR_API_KEY', 'CURSOR_API_ENDPOINT'):
        os.environ.pop(key, None)
    status = subprocess.run(['cursor-agent', 'status'], capture_output=True, text=True, timeout=20)
    if status.returncode or req['account'] not in status.stdout:
        raise SystemExit('Cursor account mismatch')
    run_dir = path.parent / req['run_name']
    if run_dir.exists():
        raise SystemExit('run exists; no automatic retry')
    run_dir.mkdir(mode=0o700)
    proc = subprocess.Popen(['cursor-agent', 'acp'], cwd='/private/tmp',
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=(run_dir / 'stderr.bin').open('wb'), start_new_session=True)
    assert proc.stdin and proc.stdout
    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)
    buf = b''
    pending: dict[int, dict] = {}
    seq = 0
    updates = []
    started = time.monotonic()
    tool_seen = False

    def send(method: str, params: dict) -> int:
        nonlocal seq
        seq += 1
        proc.stdin.write((json.dumps({'jsonrpc': '2.0', 'id': seq, 'method': method,
                                      'params': params}, separators=(',', ':')) + '\n').encode())
        proc.stdin.flush()
        return seq

    def get(wanted: int, timeout: float = 240) -> dict:
        nonlocal buf, tool_seen
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if wanted in pending:
                return pending.pop(wanted)
            if proc.poll() is not None:
                raise RuntimeError('ACP process exited')
            for key, _ in selector.select(min(2, max(0, deadline-time.monotonic()))):
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    raise RuntimeError('ACP stdout closed')
                buf += chunk
                while b'\n' in buf:
                    line, buf = buf.split(b'\n', 1)
                    event = json.loads(line)
                    method = event.get('method')
                    if method == 'session/request_permission':
                        tool_seen = True
                        proc.stdin.write((json.dumps({'jsonrpc': '2.0', 'id': event['id'],
                            'result': {'outcome': {'outcome': 'selected',
                                                   'optionId': 'reject-once'}}}) + '\n').encode())
                        proc.stdin.flush()
                    elif method == 'session/update':
                        update = event.get('params', {}).get('update', {})
                        if update.get('sessionUpdate') in ('tool_call', 'tool_call_update'):
                            tool_seen = True
                        if update.get('sessionUpdate') == 'agent_message_chunk':
                            content = update.get('content', {})
                            if isinstance(content.get('text'), str):
                                updates.append(content['text'])
                    elif 'id' in event:
                        pending[event['id']] = event
        raise TimeoutError('ACP response timeout')

    outcome = {'state': 'invalid', 'request_sha256': spec['request_sha256']}
    try:
        init = get(send('initialize', {'protocolVersion': 1,
            'clientCapabilities': {'fs': {'readTextFile': False,
                                           'writeTextFile': False}, 'terminal': False},
            'clientInfo': {'name': 'aegis-direct-image-review', 'version': '1.0.0'}}))
        if not init.get('result', {}).get('agentCapabilities', {}).get('promptCapabilities', {}).get('image'):
            raise RuntimeError('ACP image prompt unsupported')
        auth = get(send('authenticate', {'methodId': 'cursor_login'}))
        if 'error' in auth:
            raise RuntimeError('ACP auth error: ' + str(auth['error']))
        session = get(send('session/new', {'cwd': '/private/tmp', 'mcpServers': []}))
        data = session.get('result', {})
        sid = data['sessionId']
        options = {x['id']: x for x in data['configOptions']}
        if options['model']['currentValue'] != req['model']:
            changed = get(send('session/set_config_option', {'sessionId': sid,
                'configId': 'model', 'value': req['model']}))
            if 'error' in changed:
                raise RuntimeError('model selection rejected: ' + str(changed['error']))
        changed = get(send('session/set_config_option', {'sessionId': sid,
            'configId': 'mode', 'value': 'ask'}))
        if 'error' in changed:
            raise RuntimeError('ask mode rejected: ' + str(changed['error']))
        blocks = [{'type': 'text', 'text': req['prompt']}]
        for item in images:
            blocks.append({'type': 'text', 'text': item['label'] + ' image:'})
            blocks.append({'type': 'image', 'data': base64.b64encode(Path(item['path']).read_bytes()).decode(),
                           'mimeType': 'image/png'})
        result = get(send('session/prompt', {'sessionId': sid, 'prompt': blocks}), timeout=600)
        outcome.update({'state': 'complete' if 'result' in result and not tool_seen else 'invalid',
                        'stop_reason': result.get('result', {}).get('stopReason'),
                        'error': result.get('error'), 'tool_seen': tool_seen,
                        'response_text': ''.join(updates), 'model': req['model']})
    except Exception as exc:
        outcome['error'] = str(exc)
    finally:
        outcome['elapsed_seconds'] = round(time.monotonic() - started, 1)
        (run_dir / 'result.json').write_text(json.dumps(outcome, indent=2, sort_keys=True) + '\n')
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
    print(json.dumps({k: v for k, v in outcome.items() if k != 'response_text'}, sort_keys=True))
    return 0 if outcome['state'] == 'complete' else 1


if __name__ == '__main__':
    raise SystemExit(main())

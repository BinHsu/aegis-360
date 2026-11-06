#!/usr/bin/env python3
"""Inspect Cursor ACP capabilities without sending project data."""

import json
import os
import selectors
import subprocess
import time


def main() -> None:
    proc = subprocess.Popen(['cursor-agent', 'acp'], cwd='/private/tmp',
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, start_new_session=True)
    assert proc.stdin and proc.stdout
    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)
    pending = {}
    buf = b''
    next_id = 0

    def send(method, params):
        nonlocal next_id
        next_id += 1
        proc.stdin.write((json.dumps({'jsonrpc': '2.0', 'id': next_id,
                                      'method': method, 'params': params}) + '\n').encode())
        proc.stdin.flush()
        return next_id

    def get(target, timeout=30):
        nonlocal buf
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for key, _ in selector.select(min(2, deadline-time.monotonic())):
                buf += os.read(key.fd, 65536)
                while b'\n' in buf:
                    line, buf = buf.split(b'\n', 1)
                    item = json.loads(line)
                    if item.get('method') == 'session/request_permission':
                        proc.stdin.write((json.dumps({'jsonrpc': '2.0', 'id': item['id'],
                            'result': {'outcome': {'outcome': 'selected',
                                                   'optionId': 'reject-once'}}}) + '\n').encode())
                        proc.stdin.flush()
                    elif 'id' in item:
                        pending[item['id']] = item
            if target in pending:
                return pending.pop(target)
        raise TimeoutError(target)

    try:
        i = send('initialize', {'protocolVersion': 1,
            'clientCapabilities': {'fs': {'readTextFile': False,
                                           'writeTextFile': False}, 'terminal': False},
            'clientInfo': {'name': 'aegis-acp-probe', 'version': '0.1.0'}})
        print('INITIALIZE', json.dumps(get(i), sort_keys=True)[:3000], flush=True)
        i = send('authenticate', {'methodId': 'cursor_login'})
        print('AUTH', json.dumps(get(i), sort_keys=True)[:500], flush=True)
        i = send('session/new', {'cwd': '/private/tmp', 'mcpServers': []})
        session = get(i)
        print('SESSION', json.dumps({
            'sessionId': session.get('result', {}).get('sessionId'),
            'configOptions': [{ 'id': x.get('id'), 'currentValue': x.get('currentValue'),
                                'options': x.get('options') if x.get('id') != 'model' else x.get('options', [])[:3]}
                              for x in session.get('result', {}).get('configOptions', [])]},
            sort_keys=True), flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


if __name__ == '__main__':
    main()

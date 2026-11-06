#!/usr/bin/env python3
"""Supervise one owner-authorized, read-only LCS-15 Cursor image review."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value


def stop_owned(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=5)


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit('usage: run_cursor_lcs15_readonly_review.py REQUEST_MANIFEST')
    auth_path = Path(sys.argv[1]).resolve()
    root = auth_path.parent
    auth = json.loads(auth_path.read_text())
    manifest = auth['request']
    canonical = json.dumps(manifest, sort_keys=True, separators=(',', ':')).encode()
    if hashlib.sha256(canonical).hexdigest() != auth['request_sha256']:
        raise SystemExit('request manifest hash mismatch')
    if auth['request_sha256'] != '4cbf3232fd2d8e5e4871507b07bfc239ad1718c95dc977e4ab641efe8cd01533':
        raise SystemExit('request not the frozen LCS-15 review')
    if manifest['model_route'] != 'grok-4.7-high' or manifest['account'] != review_account():
        raise SystemExit('destination changed')
    if manifest['batch'] != 'one new request after v1 guard stop; no retry or added files':
        raise SystemExit('batch scope changed')
    snapshot = Path(manifest['workspace']).resolve()
    if snapshot != root / 'snapshot':
        raise SystemExit('workspace changed')
    expected = {f['name']: f for f in manifest['files']}
    if len(expected) != len(manifest['files']) or set(expected) != {p.name for p in snapshot.iterdir()}:
        raise SystemExit('snapshot entries changed')
    for name, item in expected.items():
        path = snapshot / name
        if (not path.is_file() or path.is_symlink() or
                path.stat().st_size != item['bytes'] or
                stat.S_IMODE(path.stat().st_mode) != 0o444 or
                hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']):
            raise SystemExit(f'snapshot file changed: {name}')
    if (snapshot / 'prompt.txt').read_text() != manifest['prompt']:
        raise SystemExit('prompt changed')
    expected_images = {name for name in expected if name.endswith('.png')}
    if len(expected_images) != 4 or len(expected) != 6:
        raise SystemExit('image count changed')
    cursor = shutil.which('cursor-agent')
    if not cursor:
        raise SystemExit('Cursor CLI unavailable')
    status_check = subprocess.run([cursor, 'status'], capture_output=True, text=True, timeout=20)
    if status_check.returncode or review_account() not in status_check.stdout:
        raise SystemExit('Cursor account mismatch')
    run = root / 'cursor-run-v2'
    if run.exists():
        raise SystemExit('run exists; do not retry without a new authorization')
    run.mkdir(mode=0o700)
    status_path = run / 'status.json'
    events_path = run / 'events.jsonl'
    stderr_path = run / 'stderr.bin'
    env = {key: os.environ[key] for key in ('PATH', 'HOME', 'TMPDIR', 'LANG', 'XDG_CONFIG_HOME')
           if key in os.environ}
    command = [cursor, '-p', manifest['prompt'], '--mode', 'ask', '--sandbox', 'enabled',
               '--trust', '--model', manifest['model_route'], '--workspace', str(snapshot),
               '--output-format', 'stream-json']
    started = time.monotonic()
    last_event = started
    image_reads: set[str] = set()
    counts: dict[str, int] = {}
    result_seen = False
    violation = None
    def write_status(state: str, **extra: object) -> None:
        value = {'state': state, 'elapsed_seconds': round(time.monotonic() - started, 1),
                 'images_read': len(image_reads), 'counts': counts, **extra}
        status_path.write_text(json.dumps(value, sort_keys=True, indent=2))
    write_status('starting')
    with stderr_path.open('wb') as stderr, events_path.open('wb') as events:
        process = subprocess.Popen(command, cwd=snapshot, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=stderr,
                                   start_new_session=True, bufsize=0)
        assert process.stdout is not None
        (run / 'child-pid').write_text(str(process.pid))
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        buffer = b''
        while True:
            now = time.monotonic()
            if now - started > 3600:
                violation = 'wall_limit'
            elif now - last_event > 900:
                violation = 'stall_limit'
            if violation:
                stop_owned(process)
                break
            ready = selector.select(timeout=2)
            if process.poll() is not None and not ready:
                break
            for key, _ in ready:
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                buffer += chunk
                while b'\n' in buffer:
                    line, buffer = buffer.split(b'\n', 1)
                    events.write(line + b'\n')
                    events.flush()
                    last_event = time.monotonic()
                    try:
                        event = json.loads(line)
                    except ValueError:
                        violation = 'invalid_stream_json'
                        break
                    typ = event.get('type', 'unknown')
                    counts[typ] = counts.get(typ, 0) + 1
                    if typ == 'tool_call' and event.get('subtype') == 'started':
                        call = event.get('tool_call', {})
                        if 'readToolCall' in call:
                            name = call['readToolCall'].get('args', {}).get('path', '')
                            path = Path(name).resolve()
                            if path.parent != snapshot or path.name not in expected:
                                violation = 'outside_snapshot_read'
                                break
                            if path.name in expected_images:
                                image_reads.add(path.name)
                                print('READ_IMAGE', len(image_reads), path.name, flush=True)
                        elif 'globToolCall' in call:
                            pattern = call['globToolCall'].get('args', {}).get('globPattern', '')
                            if not isinstance(pattern, str) or pattern.startswith('/') or '..' in pattern:
                                violation = 'outside_snapshot_glob'
                                break
                        elif 'grepToolCall' in call:
                            args = call['grepToolCall'].get('args', {})
                            raw_path = args.get('path', '')
                            if not isinstance(raw_path, str) or Path(raw_path).resolve() != snapshot:
                                violation = 'outside_snapshot_grep'
                                break
                            pattern = args.get('pattern', '')
                            if not isinstance(pattern, str) or len(pattern) > 500:
                                violation = 'invalid_grep_pattern'
                                break
                        else:
                            violation = 'disallowed_tool_call'
                            break
                    elif typ == 'result':
                        result_seen = event.get('subtype') == 'success'
                        print('RESULT', event.get('subtype'), flush=True)
                    write_status('running')
                if violation:
                    break
            if violation:
                stop_owned(process)
                break
            if process.poll() is not None and not selector.get_map():
                break
        code = process.wait(timeout=10)
    if buffer:
        with events_path.open('ab') as events:
            events.write(buffer)
    complete = code == 0 and not violation and result_seen and image_reads == expected_images
    write_status('complete' if complete else 'invalid', exit_code=code,
                 result_seen=result_seen, image_names=sorted(image_reads),
                 violation=violation)
    print('EXIT', code, 'complete' if complete else 'invalid', 'images', len(image_reads), flush=True)
    return 0 if complete else 1


if __name__ == '__main__':
    raise SystemExit(main())

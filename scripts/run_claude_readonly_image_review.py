#!/usr/bin/env python3
"""Run one bounded Claude visual review of the frozen Stage A snapshot."""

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
import time


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CLAUDE_REVIEW_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CLAUDE_REVIEW_ACCOUNT to the approved account')
    return value


ROOT = Path('/Volumes/T7/aegis-360-items/build/stage-a-crossview-holdout-v1')
SNAPSHOT = ROOT / 'snapshot'
AUTH = ROOT / 'send-authorization.json'
RUN = ROOT / 'claude-opus-5-5-run-v3'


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
    auth = json.loads(AUTH.read_text())
    manifest = auth['manifest']
    canonical = json.dumps(manifest, sort_keys=True, separators=(',', ':')).encode()
    if hashlib.sha256(canonical).hexdigest() != auth['manifest_sha256']:
        raise SystemExit('manifest hash mismatch')
    if manifest['workspace'] != str(SNAPSHOT) or manifest['account'] != review_account():
        raise SystemExit('review scope changed')
    expected = {entry['name']: entry for entry in manifest['files']}
    if len(expected) != 38 or set(expected) != {p.name for p in SNAPSHOT.iterdir()}:
        raise SystemExit('snapshot entries changed')
    for name, entry in expected.items():
        path = SNAPSHOT / name
        if (not path.is_file() or path.is_symlink()
                or path.stat().st_size != entry['bytes']
                or stat.S_IMODE(path.stat().st_mode) != 0o444
                or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']):
            raise SystemExit(f'snapshot changed: {name}')
    if (SNAPSHOT / 'prompt.txt').read_text() != manifest['prompt']:
        raise SystemExit('prompt changed')
    if RUN.exists():
        raise SystemExit('run exists; inspect before retry')
    claude = shutil.which('claude')
    if not claude:
        raise SystemExit('Claude CLI unavailable')
    auth_status = subprocess.run([claude, 'auth', 'status'], capture_output=True,
                                 text=True, timeout=20, check=True)
    if json.loads(auth_status.stdout).get('email') != review_account():
        raise SystemExit('Claude account mismatch')
    RUN.mkdir(mode=0o700)
    status_path = RUN / 'status.json'
    events_path = RUN / 'events.jsonl'
    stderr_path = RUN / 'stderr.bin'
    command = [claude, '-p', manifest['prompt'], '--model', 'claude-opus-5-5',
               '--permission-mode', 'plan', '--permission-prompts', 'none',
               '--tools', 'Read,Glob', '--restricted', '--safe-mode',
               '--strict-mcp-config', '--no-chrome', '--no-session-persistence',
               '--output-format', 'stream-json', '--verbose']
    env = {key: os.environ[key] for key in ('PATH', 'HOME', 'TMPDIR', 'LANG',
                                           'USER', 'LOGNAME', 'SHELL',
                                           '__CF_USER_TEXT_ENCODING')
           if key in os.environ}
    started = time.monotonic()
    last_event = started
    result_seen = False
    model_seen = False
    violation = None
    counts: dict[str, int] = {}
    def status(state: str, **extra: object) -> None:
        status_path.write_text(json.dumps({'state': state,
            'elapsed_seconds': round(time.monotonic() - started, 1),
            'event_counts': counts, 'model_seen': model_seen, **extra},
            sort_keys=True, indent=2))
    status('starting')
    with events_path.open('wb') as events, stderr_path.open('wb') as stderr:
        process = subprocess.Popen(command, cwd=SNAPSHOT, env=env,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=stderr, start_new_session=True, bufsize=0)
        assert process.stdout is not None
        (RUN / 'child-pid').write_text(str(process.pid))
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
                    if typ == 'system' and event.get('subtype') == 'init':
                        model_seen = event.get('model') == 'claude-opus-5-5'
                        if not model_seen:
                            violation = 'model_route_mismatch'
                    elif typ == 'result':
                        result_seen = event.get('subtype') == 'success' and not event.get('is_error')
                    status('running')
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
    complete = code == 0 and not violation and result_seen and model_seen
    status('complete' if complete else 'invalid', exit_code=code,
           result_seen=result_seen, violation=violation)
    print(json.dumps({'state': 'complete' if complete else 'invalid',
                      'exit_code': code, 'result_seen': result_seen,
                      'model_seen': model_seen, 'violation': violation,
                      'event_counts': counts}, sort_keys=True), flush=True)
    return 0 if complete else 1


if __name__ == '__main__':
    raise SystemExit(main())

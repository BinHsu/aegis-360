#!/usr/bin/env python3
"""Freeze the exact owner-authorized LCS-15 read-only Cursor request."""

import hashlib
import json
import os
from pathlib import Path
import stat


def review_account():
    """Approved local account; refuse to continue when it is not configured."""
    value = os.environ.get('AEGIS_CURSOR_ACP_ACCOUNT', '').strip()
    if '@' not in value:
        raise SystemExit('set AEGIS_CURSOR_ACP_ACCOUNT to the approved account')
    return value


ROOT = Path("/Volumes/T7/aegis-360-items/build/stage-a-lcs15-event-search-v1")
SNAPSHOT = ROOT / "snapshot"
MANIFEST = ROOT / "snapshot-manifest.json"
REQUEST = ROOT / "cursor-request-manifest.json"
EXPECTED_SHA256 = "efd9154d4c1d6388108af63d7778b0b01b67da60a33d1368cd0005ac28672f3d"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if REQUEST.exists() or (ROOT / "cursor-run-v1").exists():
        raise SystemExit("request or run exists")
    if sha256(MANIFEST) != EXPECTED_SHA256:
        raise SystemExit("snapshot manifest changed")
    files = json.loads(MANIFEST.read_text())["files"]
    if len(files) != 6 or sum(x["name"].endswith(".png") for x in files) != 4:
        raise SystemExit("snapshot file count changed")
    if {x["name"] for x in files} != {p.name for p in SNAPSHOT.iterdir()}:
        raise SystemExit("snapshot file set changed")
    for item in files:
        path = SNAPSHOT / item["name"]
        if (not path.is_file() or path.is_symlink()
                or stat.S_IMODE(path.stat().st_mode) != 0o444
                or path.stat().st_size != item["bytes"]
                or sha256(path) != item["sha256"]):
            raise SystemExit("snapshot file changed")
    payload = {
        "schema_version": "aegis360.cursor-lcs15-readonly-request.v1",
        "account": review_account(),
        "endpoint": "https://api2.cursor.sh (Cursor CLI default; underlying xAI endpoint not exposed)",
        "model_route": "grok-4.7-high",
        "workspace": str(SNAPSHOT),
        "snapshot_manifest_sha256": EXPECTED_SHA256,
        "files": files,
        "prompt": (SNAPSHOT / "prompt.txt").read_text(),
        "mode": "one --mode ask --sandbox enabled --trust read-only request",
        "tool_scope": "read/glob only inside frozen snapshot; no shell, browser, web, MCP or writes",
        "batch": "one request, no retry or added files",
        "outbound_scope": "four derived PNGs from public CC BY 3.0 source plus attribution and prompt",
        "cost_scope": "one Cursor Grok 4.7 High request through existing subscription; no exact CLI price cap",
        "local_label": "excluded; private local-assessment.json remains outside snapshot",
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    REQUEST.write_text(json.dumps({
        "request": payload,
        "request_sha256": hashlib.sha256(canonical).hexdigest(),
    }, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "files": len(files),
        "images": 4,
        "bytes": sum(x["bytes"] for x in files),
        "request_sha256": hashlib.sha256(canonical).hexdigest(),
        "account": payload["account"],
        "model": payload["model_route"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

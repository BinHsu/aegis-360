#!/usr/bin/env python3
"""Frozen streaming histogram scan of one manually validated local ERP source."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import subprocess


ROOT = Path("/Volumes/T7/aegis-360-items")
SOURCE = ROOT / "media/stage-a-fresh-source-v1/skraltica_360.webm"
OUTPUT = ROOT / "build/stage-a-skraltica-positive-search-v1"
SOURCE_SHA256 = "f77f441120c7f81af1e7d01630c606e474bc84ff5e1ef6deb5c5535371e555fb"
WIDTH, HEIGHT, FPS = 160, 80, 2
START, END = 1.0, 112.0
FRAME_BYTES = WIDTH * HEIGHT * 3


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def histogram(frame: bytes) -> list[float]:
    bins = [0] * 512
    for index in range(0, len(frame), 3):
        r, g, b = frame[index:index + 3]
        bins[((r >> 5) << 6) | ((g >> 5) << 3) | (b >> 5)] += 1
    return [value / (WIDTH * HEIGHT) for value in bins]


def js_divergence(first: list[float], second: list[float]) -> float:
    total = 0.0
    for a, b in zip(first, second, strict=True):
        midpoint = (a + b) / 2
        if a:
            total += a * math.log2(a / midpoint) / 2
        if b:
            total += b * math.log2(b / midpoint) / 2
    return total


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit("output exists; inspect before rerun")
    if sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("source hash mismatch")
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
        "-threads", "2", "-i", str(SOURCE), "-ss", str(START),
        "-t", str(END - START),
        "-vf", f"fps={FPS},scale={WIDTH}:{HEIGHT}:flags=area,format=rgb24",
        "-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdout is not None and process.stderr is not None
    previous = None
    scores = []
    frame_index = 0
    while True:
        frame = process.stdout.read(FRAME_BYTES)
        if not frame:
            break
        if len(frame) != FRAME_BYTES:
            process.kill()
            raise SystemExit("short frame")
        current = histogram(frame)
        if previous is not None:
            center = START + frame_index / FPS
            if 6 <= center <= 107:
                scores.append({
                    "center_seconds": center,
                    "js_divergence": round(js_divergence(previous, current), 9),
                })
        previous = current
        frame_index += 1
    error = process.stderr.read()
    if process.wait(timeout=30) or error:
        raise SystemExit(f"FFmpeg failed: {error[:300]!r}")
    ranked = sorted(scores, key=lambda row: (-row["js_divergence"], row["center_seconds"]))
    selected = []
    for row in ranked:
        if all(abs(row["center_seconds"] - prior["center_seconds"]) >= 3
               for prior in selected):
            selected.append(row)
        if len(selected) == 5:
            break
    if len(selected) != 5 or sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("selection or final source hash failed")
    OUTPUT.mkdir(parents=True)
    key = OUTPUT / "hidden-search-key.json"
    key.write_text(json.dumps({
        "schema_version": "aegis360.stage-a-skraltica-search.v1",
        "source_sha256": SOURCE_SHA256,
        "range_seconds": [START, END],
        "sampling": f"ffmpeg-fps-{FPS}-rgb-{WIDTH}x{HEIGHT}-8x8x8-histogram-js",
        "decoded_frames": frame_index,
        "eligible_pairs": len(scores),
        "selected": selected,
    }, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "decoded_frames": frame_index,
        "eligible_pairs": len(scores),
        "selected_count": len(selected),
        "hidden_key_sha256": sha256(key),
    }, sort_keys=True))


if __name__ == "__main__":
    main()

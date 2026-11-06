#!/usr/bin/env python3
"""Render the single frozen LCS-15 event packet into a read-only local snapshot."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


ROOT = Path("/Volumes/T7/aegis-360-items")
SOURCE = ROOT / "media/stage-a-lcs15-event-search-v1/lcs15_launch_360.webm"
SEARCH = ROOT / "build/stage-a-lcs15-event-search-v1"
SOURCE_SHA256 = "ac8b11ae03608825ba85d0de268323786370223a43725a740d359eb1747e0dde"
OFFSETS = ((-5.0, "early_near"), (-0.25, "before"),
           (0.25, "after"), (5.0, "late_near"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    snapshot, qa = SEARCH / "snapshot", SEARCH / "qa"
    if snapshot.exists() or qa.exists():
        raise SystemExit("render output exists; inspect before rerun")
    if sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("source mismatch")
    key = json.loads((SEARCH / "hidden-event-key.json").read_text())
    if key["source_sha256"] != SOURCE_SHA256 or len(key["selected"]) != 1:
        raise SystemExit("frozen key mismatch")
    case = key["selected"][0]
    if case["case_id"] != "case-01" or case["center_seconds"] != 42.0:
        raise SystemExit("unexpected center")
    snapshot.mkdir()
    qa.mkdir()
    filters = ["[0:v:0]split=4[a][b][c][d]"]
    for index, (tag, yaw) in enumerate(zip("abcd", (0, 90, 180, -90), strict=True)):
        filters.append(
            f"[{tag}]v360=input=equirect:output=flat:w=320:h=180:"
            f"yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{index}]"
        )
    filters.extend([
        "[v0][v1]hstack=inputs=2[top]",
        "[v2][v3]hstack=inputs=2[bottom]",
        "[top][bottom]vstack=inputs=2[out]",
    ])
    sheet = Image.new("RGB", (1280, 720))
    draw = ImageDraw.Draw(sheet)
    for index, (offset, label) in enumerate(OFFSETS):
        output = snapshot / f"case-01-{label}.png"
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
            "-ss", f"{case['center_seconds'] + offset:.3f}", "-i", str(SOURCE),
            "-filter_complex", ";".join(filters), "-map", "[out]",
            "-frames:v", "1", str(output),
        ], check=True, timeout=60)
        with Image.open(output) as image:
            if image.format != "PNG" or image.mode != "RGB" or image.size != (640, 360):
                raise SystemExit("render image contract failed")
            sheet.paste(image, ((index % 2) * 640, (index // 2) * 360))
        draw.text(((index % 2) * 640 + 8, (index // 2) * 360 + 8),
                  label, fill="yellow", stroke_width=2, stroke_fill="black")
        output.chmod(0o444)
    sheet.save(qa / "case-01.png")
    if sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("source changed")
    (snapshot / "prompt.txt").write_text(
        "Review one anonymous 360-video center case from four sampled silent "
        "2x2 cardinal-view images at 110-degree FOV. early_near is -5s, "
        "before is -0.25s, after is +0.25s, and late_near is +5s. Read every "
        "image. Decide from before/after first whether a discrete center "
        "story_change or capture_artifact is supported, refuted, or "
        "unassessable. A story_change may be an action onset or substantive "
        "change in the main scene, but ordinary continuous motion alone is "
        "insufficient. Context may explain but cannot establish the exact "
        "center event. Return JSON with class, observed visual evidence, "
        "and uncertainty. Do not infer audio or unsampled frames."
    )
    (snapshot / "prompt.txt").chmod(0o444)
    (snapshot / "ATTRIBUTION.txt").write_text(
        "360 Video of LCS-15 Christening and Launch by U.S. Navy, CC BY 3.0; "
        "reprojected/modified by aegis-360. "
        "https://commons.wikimedia.org/wiki/File:360_Video_of_LCS-15_Christening_and_Launch.webm "
        "https://creativecommons.org/licenses/by/3.0/\n"
    )
    (snapshot / "ATTRIBUTION.txt").chmod(0o444)
    files = [{"name": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
             for path in sorted(snapshot.iterdir())]
    manifest = SEARCH / "snapshot-manifest.json"
    manifest.write_text(json.dumps({
        "schema_version": "aegis360.stage-a-lcs15-snapshot.v1",
        "files": files,
    }, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "images": len(files) - 2, "bytes": sum(x["bytes"] for x in files),
        "manifest_sha256": sha256(manifest),
    }, sort_keys=True))


if __name__ == "__main__":
    main()

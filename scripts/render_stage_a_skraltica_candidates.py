#!/usr/bin/env python3
"""Render frozen Škraltica center packets and local QA sheets on T7."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


ROOT = Path("/Volumes/T7/aegis-360-items")
SOURCE = ROOT / "media/stage-a-fresh-source-v1/skraltica_360.webm"
SEARCH = ROOT / "build/stage-a-skraltica-positive-search-v1"
SNAPSHOT = SEARCH / "snapshot"
QA = SEARCH / "qa"
SOURCE_SHA256 = "f77f441120c7f81af1e7d01630c606e474bc84ff5e1ef6deb5c5535371e555fb"
OFFSETS = ((-5.0, "early_near"), (-0.25, "before"),
           (0.25, "after"), (5.0, "late_near"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    if SNAPSHOT.exists() or QA.exists():
        raise SystemExit("output exists; inspect before rerun")
    if sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("source hash mismatch")
    key = json.loads((SEARCH / "hidden-search-key.json").read_text())
    if key["source_sha256"] != SOURCE_SHA256 or len(key["selected"]) != 5:
        raise SystemExit("frozen search key mismatch")
    SNAPSHOT.mkdir()
    QA.mkdir()
    ff = ["[0:v:0]split=4[a][b][c][d]"]
    for index, (tag, yaw) in enumerate(zip("abcd", (0, 90, 180, -90), strict=True)):
        ff.append(f"[{tag}]v360=input=equirect:output=flat:w=320:h=180:"
                  f"yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{index}]")
    ff.extend(["[v0][v1]hstack=inputs=2[top]",
               "[v2][v3]hstack=inputs=2[bottom]",
               "[top][bottom]vstack=inputs=2[out]"])
    cases = []
    for index, row in enumerate(key["selected"], 1):
        case_id = f"case-{index:02d}"
        center = row["center_seconds"]
        cases.append({"case_id": case_id, **row})
        sheet = Image.new("RGB", (1280, 720))
        draw = ImageDraw.Draw(sheet)
        for offset_index, (offset, label) in enumerate(OFFSETS):
            output = SNAPSHOT / f"{case_id}-{label}.png"
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
                "-ss", f"{center + offset:.3f}", "-i", str(SOURCE),
                "-filter_complex", ";".join(ff), "-map", "[out]",
                "-frames:v", "1", str(output),
            ], check=True, timeout=60)
            with Image.open(output) as image:
                if image.format != "PNG" or image.size != (640, 360):
                    raise SystemExit("render mode/shape mismatch")
                sheet.paste(image.convert("RGB"),
                            ((offset_index % 2) * 640, (offset_index // 2) * 360))
            draw.text(((offset_index % 2) * 640 + 8,
                       (offset_index // 2) * 360 + 8),
                      label, fill="yellow", stroke_width=2, stroke_fill="black")
            output.chmod(0o444)
        sheet.save(QA / f"{case_id}.png")
        print("rendered", case_id, flush=True)
    if sha256(SOURCE) != SOURCE_SHA256:
        raise SystemExit("source changed during rendering")
    prompt = (
        "Review only the frozen 360-video center cases included in this snapshot. "
        "Each case has early_near (-5 s), before (-0.25 s), after (+0.25 s), "
        "and late_near (+5 s) sampled silent 2x2 cardinal-view PNGs at 110-degree FOV. "
        "Read all images. Decide from the before/after pair first whether a discrete "
        "center story_change or capture_artifact is supported, refuted, or unassessable. "
        "Context may explain but cannot establish an exact center event. Return one "
        "JSON object per case with class, observed visual evidence, and uncertainty. "
        "Do not infer audio or unsampled frames."
    )
    (SNAPSHOT / "prompt.txt").write_text(prompt)
    (SNAPSHOT / "prompt.txt").chmod(0o444)
    (SNAPSHOT / "ATTRIBUTION.txt").write_text(
        "Škraltica 360 by Bojan Pintar, CC BY 3.0; "
        "reprojected/modified by aegis-360. "
        "https://commons.wikimedia.org/wiki/File:%C5%A0kraltica_360.webm "
        "https://creativecommons.org/licenses/by/3.0/\n"
    )
    (SNAPSHOT / "ATTRIBUTION.txt").chmod(0o444)
    files = [{"name": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
             for path in sorted(SNAPSHOT.iterdir())]
    (SEARCH / "candidate-key.json").write_text(
        json.dumps({"cases": cases}, indent=2, sort_keys=True) + "\n")
    manifest = SEARCH / "snapshot-manifest.json"
    manifest.write_text(json.dumps({
        "schema_version": "aegis360.stage-a-skraltica-snapshot.v1",
        "files": files,
    }, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "cases": len(cases), "images": len(files) - 2,
        "snapshot_manifest_sha256": sha256(manifest),
    }, sort_keys=True))


if __name__ == "__main__":
    main()

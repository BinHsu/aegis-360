#!/usr/bin/env python3
"""Validate the vendor-neutral repository handoff contract."""

from __future__ import annotations

import argparse
from datetime import datetime
import os
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
HANDOFF_PATH = "docs/handoff/current.md"
HANDOFF = ROOT / HANDOFF_PATH
MAIN_BRANCH = "main"
STATUS = ROOT / "docs/status.md"
MAX_HANDOFF_LINES = 250
MAX_STATUS_LINES = 200
REQUIRED_HEADINGS = (
    "## Objective",
    "## Last completed milestone",
    "## Repository state",
    "## Verified",
    "## Rejected",
    "## Pending",
    "## Next commands",
    "## External artifacts",
    "## Active agents",
    "## Safety and claims",
)
REQUIRED_METADATA = (
    "Updated",
    "Repository",
    "Branch",
    "Baseline commit",
    "Remote status",
    "Working tree at checkpoint",
)
FORBIDDEN_PATTERNS = (
    (r"/Users/", "absolute macOS user path"),
    (r"/Volumes/", "absolute macOS volume path"),
    (r"\bfile://", "file URI"),
    (r"(?i)\bsee (the )?(above|previous) (chat|conversation)\b",
     "prior-chat dependency"),
    (r"(?i)\b(open|switch to) agent [0-9a-f-]{8,}\b",
     "opaque agent-session dependency"),
)
FORBIDDEN_HISTORY_HEADINGS = re.compile(
    r"(?im)^##\s+(history|timeline|previous checkpoints?|checkpoint history)\s*$"
)
SIGNIFICANT_PREFIXES = (
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    ".github/",
    "benchmarks/",
    "config/",
    "docs/adr/",
    "docs/design/",
    "docs/experiments/",
    "docs/research/",
    "docs/README.md",
    "docs/status.md",
    "scripts/",
    "src/",
    "tests/",
    "tools/",
)


def parse_handoff(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if not text.startswith("# Current handoff\n"):
        errors.append("document must start with '# Current handoff'")
    metadata: dict[str, str] = {}
    first_heading = min(
        (text.find(heading) for heading in REQUIRED_HEADINGS if heading in text),
        default=len(text),
    )
    for line in text[:first_heading].splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            metadata[key] = value.strip()
    for field in REQUIRED_METADATA:
        if not metadata.get(field):
            errors.append(f"missing metadata: {field}")
    positions = []
    for heading in REQUIRED_HEADINGS:
        position = text.find(heading)
        if position < 0:
            errors.append(f"missing heading: {heading}")
        positions.append(position)
    present_positions = [position for position in positions if position >= 0]
    if present_positions != sorted(present_positions):
        errors.append("required headings are out of order")
    for pattern, label in FORBIDDEN_PATTERNS:
        if re.search(pattern, text):
            errors.append(f"handoff contains forbidden {label}")
    if "```sh" not in section(text, "## Next commands"):
        errors.append("Next commands must contain a sh code fence")
    if len(text.splitlines()) > MAX_HANDOFF_LINES:
        errors.append(
            f"current handoff exceeds {MAX_HANDOFF_LINES} lines; replace "
            "superseded content instead of appending history"
        )
    if FORBIDDEN_HISTORY_HEADINGS.search(text):
        errors.append("current handoff must not contain a history or timeline section")
    return metadata, errors


def validate_status(text: str) -> list[str]:
    errors: list[str] = []
    if not text.startswith("# Project status\n"):
        errors.append("status document must start with '# Project status'")
    if len(text.splitlines()) > MAX_STATUS_LINES:
        errors.append(
            f"status document exceeds {MAX_STATUS_LINES} lines; replace "
            "superseded content instead of appending history"
        )
    if FORBIDDEN_HISTORY_HEADINGS.search(text):
        errors.append("status document must not contain a history or timeline section")
    return errors


def section(text: str, heading: str) -> str:
    start = text.find(heading)
    if start < 0:
        return ""
    next_heading = text.find("\n## ", start + len(heading))
    return text[start: next_heading if next_heading >= 0 else len(text)]


def git(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *arguments], cwd=ROOT, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )


def requires_handoff_update(paths: list[str]) -> bool:
    significant = any(
        path == prefix or path.startswith(prefix)
        for path in paths
        for prefix in SIGNIFICANT_PREFIXES
    )
    return significant and HANDOFF_PATH not in paths


def resolve_branch() -> tuple[str, bool, str | None]:
    """Return (branch, detached, error).

    GitHub checks out pull requests as a detached merge commit, so the branch
    under review is only available from GITHUB_HEAD_REF. A real checked-out
    branch always wins over the environment.
    """
    current = git("branch", "--show-current")
    if current.returncode:
        return "", False, f"cannot determine Git branch: {current.stderr.strip()}"
    name = current.stdout.strip()
    if name:
        return name, False, None
    name = os.environ.get("GITHUB_HEAD_REF", "").strip()
    if name:
        return name, True, None
    return "", True, (
        "cannot determine Git branch: HEAD is detached and GITHUB_HEAD_REF is not set"
    )


def handoff_is_committed() -> bool:
    """Return whether current.md is tracked and identical to HEAD."""
    state = git("status", "--porcelain", "--", HANDOFF_PATH)
    return state.returncode == 0 and not state.stdout.strip()


def validate_repository(metadata: dict[str, str], base_ref: str | None) -> list[str]:
    errors: list[str] = []
    updated = metadata.get("Updated")
    if updated:
        try:
            parsed = datetime.fromisoformat(updated)
            if parsed.tzinfo is None:
                errors.append("Updated must include a timezone")
        except ValueError:
            errors.append("Updated must be an ISO 8601 timestamp")
    repository = metadata.get("Repository")
    if repository and repository != ROOT.name:
        errors.append(f"Repository must be {ROOT.name!r}")
    branch, detached, branch_error = resolve_branch()
    recorded = metadata.get("Branch")
    if branch_error:
        errors.append(branch_error)
    elif recorded and recorded != branch:
        # Merging a pull request brings its checkpoint, naming the merged
        # branch, onto main. That is history, not a mistake, until someone
        # edits the checkpoint on main.
        if branch == MAIN_BRANCH and not detached and handoff_is_committed():
            print(
                f"handoff notice: checkpoint was inherited from {recorded!r}; "
                f"set Branch to {MAIN_BRANCH} at the next checkpoint on {MAIN_BRANCH}"
            )
        else:
            errors.append(
                "Branch metadata does not match the checked-out branch "
                f"(recorded {recorded!r}, expected {branch!r})"
            )
    baseline = metadata.get("Baseline commit")
    if baseline:
        exists = git("cat-file", "-e", f"{baseline}^{{commit}}")
        if exists.returncode:
            errors.append("Baseline commit does not exist")
        else:
            ancestor = git("merge-base", "--is-ancestor", baseline, "HEAD")
            if ancestor.returncode:
                errors.append("Baseline commit is not an ancestor of HEAD")
            elif base_ref and detached and not branch_error:
                # Squash and rebase merges drop branch-only commits, which
                # would leave main with an unreachable baseline.
                on_base = git("merge-base", "--is-ancestor", baseline, base_ref)
                if on_base.returncode:
                    errors.append(
                        "Baseline commit must already be on the pull request's "
                        "base branch"
                    )
    if base_ref:
        changed = git("diff", "--name-only", f"{base_ref}...HEAD")
        if changed.returncode:
            errors.append(f"cannot compare base ref {base_ref!r}: {changed.stderr.strip()}")
        else:
            paths = [line for line in changed.stdout.splitlines() if line]
            if requires_handoff_update(paths):
                errors.append(
                    "operationally significant files changed without "
                    "docs/handoff/current.md"
                )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--base-ref",
        help="fail if significant changes since this Git revision omit current.md",
    )
    arguments = parser.parse_args()
    try:
        text = HANDOFF.read_text(encoding="utf-8")
    except OSError as error:
        print(f"handoff validation failed: {error}", file=sys.stderr)
        return 1
    try:
        status_text = STATUS.read_text(encoding="utf-8")
    except OSError as error:
        print(f"handoff validation failed: {error}", file=sys.stderr)
        return 1
    metadata, errors = parse_handoff(text)
    errors.extend(validate_status(status_text))
    errors.extend(validate_repository(metadata, arguments.base_ref))
    if errors:
        for error in errors:
            print(f"handoff validation failed: {error}", file=sys.stderr)
        return 1
    print("handoff contract passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

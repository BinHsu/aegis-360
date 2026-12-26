#!/usr/bin/env python3
"""Run an ordered Stage A v2 diagnostic through a restricted adapter or replay.

The JSON schedule is an array of {inputs, expected_fields, expected_class,
missing_anchor}. Inputs contain packet_id and the four binding SHA-256 values.
The adapter receives only the opaque packet ID and must enforce isolation,
resource limits and receipt checks before returning (stdout, invocation_failed).
An operational failure stops the schedule. A semantic miss does not.

CLI replay consumes CAPTURES/<packet_id>/{stdout.bin,execution.json} where the
JSON is {"invocation_failed": bool, "stdout_sha256": hex}. This is diagnostic
only. No native process, inference authority or frozen runtime is supplied.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from aegis360.sparse_story_semantics import PACKET, _decode_raw, _hashes, derive_event_class
from aegis360.stage_a_failure_v2 import (
    bind_failure_abstention_v2, build_operational_failure_v2, select_failure_reason_v2,
)
from aegis360.stage_a_observation_v2 import bind_observation_v2, materialize_observation

HASH_KEYS = {"private_packet_sha256", "adapter_projection_sha256",
             "model_asset_sha256", "prompt_schema_bundle_sha256"}


class CaptureError(Exception):
    """Replay input cannot be trusted as evidence of an invocation."""


def validate_schedule(schedule):
    if not isinstance(schedule, list) or not 1 <= len(schedule) <= 40:
        raise ValueError("expected one to forty held-out cases")
    seen = set()
    for case in schedule:
        if (not isinstance(case, dict)
                or set(case) != {"inputs", "expected_fields", "expected_class", "missing_anchor"}
                or type(case["missing_anchor"]) is not bool):
            raise ValueError("invalid held-out case")
        inputs = case["inputs"]
        if not isinstance(inputs, dict) or set(inputs) != HASH_KEYS | {"packet_id"}:
            raise ValueError("invalid packet inputs")
        packet = inputs["packet_id"]
        if not isinstance(packet, str) or not PACKET.fullmatch(packet) or packet in seen:
            raise ValueError("invalid or repeated packet")
        seen.add(packet)
        _hashes(**{key: inputs[key] for key in HASH_KEYS})
        if derive_event_class(case["expected_fields"]) != case["expected_class"]:
            raise ValueError("inconsistent expected class")


def run_schedule(schedule, invoke):
    validate_schedule(schedule)
    rows = []
    for case in schedule:
        inputs = case["inputs"]
        missing = case["missing_anchor"]
        try:
            raw, failed = (b"", False) if missing else invoke(inputs["packet_id"])
        except CaptureError as error:
            # Never bind invented output bytes or discard earlier observations.
            rows.append(dict(state="capture_error", packet_id=inputs["packet_id"],
                             reason=str(error)))
            break
        capture = dict(raw_output=raw, missing_anchor=missing, invocation_failed=failed)
        if select_failure_reason_v2(**capture):
            failure = build_operational_failure_v2(**inputs, **capture)
            evidence = bind_failure_abstention_v2(failure=failure, **inputs, **capture)
            rows.append(dict(state="operational_failure", failure=failure, evidence=evidence))
            break
        evidence = bind_observation_v2(**inputs, raw_output=raw)
        observed = materialize_observation(evidence["wire_observation"])
        mismatches = {key: {"expected": value, "observed": observed[key]}
                      for key, value in case["expected_fields"].items() if observed[key] != value}
        class_match = evidence["event_class"] == case["expected_class"]
        rows.append(dict(state="observation_complete", evidence=evidence,
                         class_match=class_match, field_mismatches=mismatches,
                         foreground_correct="foreground_rearrangement" not in mismatches,
                         semantic_match=class_match and not mismatches))
    return dict(acceptance_authority=False, rows=rows,
                semantic_authority="ADR 0012",
                prompt_version="stage-a-visible-state-v2",
                prompt_sha256=hashlib.sha256(
                    (REPO / "prompts/stage-a-visible-state-v2/prompt.txt").read_bytes()
                ).hexdigest(),
                stopped=rows[-1]["state"] != "observation_complete")


def replay(schedule, captures):
    def read_capture(packet):
        folder = captures / packet
        try:
            with (folder / "execution.json").open("rb") as stream:
                metadata = stream.read(65537)
            with (folder / "stdout.bin").open("rb") as stream:
                raw = stream.read(65537)
            if max(len(metadata), len(raw)) > 65536:
                raise CaptureError("oversized_capture")
            execution = _decode_raw(metadata)
        except OSError as error:
            raise CaptureError("unavailable_capture") from error
        except (ValueError, RecursionError) as error:
            raise CaptureError("invalid_metadata") from error
        if (not isinstance(execution, dict)
                or set(execution) != {"invocation_failed", "stdout_sha256"}
                or type(execution["invocation_failed"]) is not bool):
            raise CaptureError("invalid_metadata")
        if hashlib.sha256(raw).hexdigest() != execution["stdout_sha256"]:
            raise CaptureError("changed_capture")
        return raw, execution["invocation_failed"]
    return run_schedule(schedule, read_capture)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path)
    parser.add_argument("captures", type=Path)
    args = parser.parse_args()
    report = replay(_decode_raw(args.schedule.read_bytes()), args.captures)
    print(json.dumps(report, sort_keys=True))
    return int(report["stopped"])


if __name__ == "__main__":
    sys.exit(main())

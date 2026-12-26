"""Offline v2 runner and operational failure binding. No model launch."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from aegis360.sparse_story_semantics import ABSTENTION, canonical_failure_bytes
from aegis360.stage_a_failure_v2 import (
    bind_failure_abstention_v2, build_operational_failure_v2,
    validate_failure_bound_observation_v2,
)
from aegis360.stage_a_observation_v2 import WIRE_FIELDS
from run_stage_a_factorial_heldout_v2 import replay, run_schedule
from stage_a_factorial_heldout_mapping import build_expectation


def case(number=1):
    target = build_expectation(32, True)
    inputs = dict(packet_id=f"packet-{number:020x}", private_packet_sha256="a"*64,
                  adapter_projection_sha256="b"*64, model_asset_sha256="c"*64,
                  prompt_schema_bundle_sha256="d"*64)
    return dict(inputs=inputs, expected_fields=target["raw_observation"],
                expected_class=target["expected_class"], missing_anchor=False)


def wire(fields):
    return json.dumps({key: fields[key] for key in WIRE_FIELDS}, indent=1).encode()


class HeldOutV2Tests(unittest.TestCase):
    def test_status_and_event_class_are_separate(self):
        raw = wire(case()["expected_fields"])
        captures = iter([wire(ABSTENTION), raw])
        result = run_schedule([case(), case(2)], lambda packet: (next(captures), False))
        self.assertFalse(result["stopped"])
        weak, mixed = result["rows"]
        self.assertFalse(weak["semantic_match"])
        self.assertEqual(weak["evidence"]["derived_status"], "abstain")
        self.assertEqual(mixed["evidence"]["derived_status"], "observed")
        self.assertEqual(mixed["evidence"]["event_class"], "abstain")
        self.assertTrue(mixed["semantic_match"])
        self.assertEqual(mixed["evidence"]["inputs"]["raw_output_sha256"],
                         hashlib.sha256(raw).hexdigest())
        with self.assertRaisesRegex(ValueError, "successful"):
            build_operational_failure_v2(**case()["inputs"], raw_output=raw,
                                         missing_anchor=False, invocation_failed=False)

    def test_invalid_wire_stops_without_retry_or_semantic_score(self):
        for raw, reason in [
            (b"", "invocation_failure"), (b"x"*65537, "invocation_failure"),
            (b'{"a":1,"a":2}', "malformed_json"), (b"NaN", "malformed_json"),
            (b"[]", "schema_violation"), (b"{}", "schema_violation"),
            (json.dumps(ABSTENTION).encode(), "forbidden_field"),
            (wire({**ABSTENTION, "activity_relation": "bad"}), "schema_violation"),
        ]:
            with self.subTest(reason=reason):
                calls = []
                def invoke(packet):
                    calls.append(packet)
                    return raw, False
                result = run_schedule([case(), case(2)], invoke)
                self.assertTrue(result["stopped"])
                self.assertEqual(calls, [case()["inputs"]["packet_id"]])
                row, = result["rows"]
                self.assertEqual(row["failure"]["reason"], reason)
                self.assertNotIn("semantic_match", row)
                self.assertIsNone(row["evidence"]["wire_observation"])
                self.assertFalse(row["evidence"]["authority"]["semantic_observation"])

    def test_failure_rebinds_exact_bytes_flags_and_lineage(self):
        inputs = dict(**case()["inputs"], raw_output=wire(ABSTENTION),
                      missing_anchor=False, invocation_failed=True)
        failure = build_operational_failure_v2(**inputs)
        self.assertEqual(failure["reason"], "invocation_failure")
        evidence = bind_failure_abstention_v2(failure=failure, **inputs)
        self.assertEqual(evidence["inputs"]["operational_failure_sha256"],
                         hashlib.sha256(canonical_failure_bytes(failure)).hexdigest())
        validate_failure_bound_observation_v2(evidence, failure=failure, **inputs)
        for change in [dict(raw_output=inputs["raw_output"] + b" "),
                       dict(invocation_failed=False), dict(model_asset_sha256="f"*64),
                       dict(missing_anchor=1)]:
            with self.assertRaises(ValueError):
                bind_failure_abstention_v2(failure=failure, **{**inputs, **change})
        forged = copy.deepcopy(failure)
        forged["raw_output_present"] = 1
        with self.assertRaises(ValueError):
            bind_failure_abstention_v2(failure=forged, **inputs)

    def test_preflight_and_missing_anchor_do_not_invoke(self):
        for bad in [[case(), case()], [case(), {**case(2), "expected_class": "story_change"}]]:
            with self.assertRaises(ValueError):
                run_schedule(bad, self.fail)
        result = run_schedule([{**case(), "missing_anchor": True}], self.fail)
        self.assertEqual(result["rows"][0]["failure"]["reason"], "missing_anchor")

    def test_replay_checks_stdout_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / case()["inputs"]["packet_id"]
            folder.mkdir()
            raw = wire(ABSTENTION)
            (folder / "stdout.bin").write_bytes(raw)
            (folder / "execution.json").write_text(json.dumps(dict(
                invocation_failed=False, stdout_sha256=hashlib.sha256(raw).hexdigest())))
            first = replay([case()], Path(directory))
            self.assertFalse(first["stopped"])
            self.assertEqual(first["semantic_authority"], "ADR 0012")
            self.assertEqual(first["prompt_version"], "stage-a-visible-state-v2")
            prompt = ROOT / "prompts/stage-a-visible-state-v2/prompt.txt"
            self.assertEqual(first["prompt_sha256"], hashlib.sha256(prompt.read_bytes()).hexdigest())
            second = Path(directory) / case(2)["inputs"]["packet_id"]
            second.mkdir()
            meta = (folder / "execution.json").read_bytes()
            for data, header, reason in [
                (None, meta, "unavailable_capture"),
                (raw + b" ", meta, "changed_capture"),
                (b"x"*65537, meta, "oversized_capture"),
                (raw, b"x"*65537, "oversized_capture"),
                (raw, b"{", "invalid_metadata"),
                (raw, meta.replace(b"false", b"0"), "invalid_metadata"),
            ]:
                with self.subTest(reason=reason):
                    (second / "execution.json").write_bytes(header)
                    if data is not None:
                        (second / "stdout.bin").write_bytes(data)
                    report = replay([case(), case(2), case(3)], Path(directory))
                    self.assertTrue(report["stopped"])
                    completed, error = report["rows"]
                    self.assertEqual(completed, first["rows"][0])
                    self.assertEqual(error, dict(state="capture_error", reason=reason,
                                                 packet_id=case(2)["inputs"]["packet_id"]))

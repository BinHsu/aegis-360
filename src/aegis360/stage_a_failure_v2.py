"""Operational failures for the ten-field Stage A wire contract.

A failed invocation never supplies semantic fields, even when stdout happens
to parse. Its canonical abstention is a fallback, not a model prediction.
"""
from __future__ import annotations

import hashlib
from typing import Mapping

from .sparse_story_semantics import (
    ABSTENTION, AUTHORITY, PACKET, PRIVACY, _decode_raw, _hashes,
    canonical_failure_bytes,
)
from .stage_a_observation_v2 import (
    EVIDENCE_SCHEMA, WIRE_FIELDS, WIRE_SCHEMA, materialize_observation,
)

FAILURE_SCHEMA = "aegis360.sparse-story-operational-failure.v2"


def select_failure_reason_v2(*, raw_output: bytes, missing_anchor: bool,
                             invocation_failed: bool) -> str | None:
    if not isinstance(raw_output, bytes):
        raise ValueError("captured stdout must be exact bytes")
    if type(missing_anchor) is not bool or type(invocation_failed) is not bool:
        raise ValueError("operational state flags must be booleans")
    if missing_anchor:
        return "missing_anchor"
    if invocation_failed or not raw_output or len(raw_output) > 65536:
        return "invocation_failure"
    try:
        wire = _decode_raw(raw_output)
    except (ValueError, RecursionError):
        return "malformed_json"
    if isinstance(wire, Mapping) and set(wire).difference(WIRE_FIELDS):
        return "forbidden_field"
    try:
        materialize_observation(wire)
    except ValueError:
        return "schema_violation"
    return None


def build_operational_failure_v2(*, packet_id: str, private_packet_sha256: str,
        adapter_projection_sha256: str, model_asset_sha256: str,
        prompt_schema_bundle_sha256: str, raw_output: bytes,
        missing_anchor: bool, invocation_failed: bool) -> dict:
    if not isinstance(packet_id, str) or not PACKET.fullmatch(packet_id):
        raise ValueError("sparse-story packet ID is invalid")
    inputs = dict(private_packet_sha256=private_packet_sha256,
                  adapter_projection_sha256=adapter_projection_sha256,
                  model_asset_sha256=model_asset_sha256,
                  prompt_schema_bundle_sha256=prompt_schema_bundle_sha256)
    _hashes(**inputs)
    reason = select_failure_reason_v2(raw_output=raw_output,
        missing_anchor=missing_anchor, invocation_failed=invocation_failed)
    if reason is None:
        raise ValueError("successful observation cannot produce a failure artifact")
    return {
        "schema_version": FAILURE_SCHEMA, "packet_id": packet_id,
        "inputs": inputs, "reason": reason,
        "raw_output_present": bool(raw_output),
        "raw_output_sha256": hashlib.sha256(raw_output).hexdigest(),
        "privacy": dict(PRIVACY),
        "authority": {"operational_failure": True, "semantic_boundary": False,
                      "camera": False, "reorder": False, "render": False},
    }


def validate_operational_failure_v2(document, **inputs) -> None:
    expected = build_operational_failure_v2(**inputs)
    if document != expected or canonical_failure_bytes(document) != canonical_failure_bytes(expected):
        raise ValueError("v2 failure must exactly derive from captured state")


def bind_failure_abstention_v2(*, failure: Mapping, **inputs) -> dict:
    """Require independent packet lineage and captured state for revalidation."""
    validate_operational_failure_v2(failure, **inputs)
    digest = hashlib.sha256(canonical_failure_bytes(failure)).hexdigest()
    return {
        "schema_version": EVIDENCE_SCHEMA, "packet_id": failure["packet_id"],
        "inputs": {**failure["inputs"], "raw_output_sha256": failure["raw_output_sha256"],
                   "operational_failure_sha256": digest},
        "wire_schema_version": WIRE_SCHEMA, "wire_observation": None,
        "derived_status": ABSTENTION["status"], "event_class": "abstain",
        "status_provenance": "operational_failure",
        "privacy": dict(PRIVACY), "authority": {**AUTHORITY, "semantic_observation": False},
    }


def validate_failure_bound_observation_v2(document, **inputs) -> None:
    expected = bind_failure_abstention_v2(**inputs)
    if document != expected or canonical_failure_bytes(document) != canonical_failure_bytes(expected):
        raise ValueError("v2 failure-bound abstention must exactly derive from captured state")

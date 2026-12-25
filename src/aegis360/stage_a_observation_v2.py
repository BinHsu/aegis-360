"""Ten-field v2 wire observation; status is derived, never emitted by the model."""

from __future__ import annotations

import hashlib
from typing import Mapping

from .sparse_story_semantics import (
    ABSTENTION, AUTHORITY, FIELDS, PACKET, PRIVACY, _decode_raw, _hashes,
    derive_event_class, validate_raw_observation)


WIRE_SCHEMA = "aegis360.sparse-story-raw-observation.v2"
EVIDENCE_SCHEMA = "aegis360.sparse-story-semantic-evidence.v2"
STATUS_PROVENANCE = "derived_from_ten_wire_fields"
WIRE_FIELDS = tuple(field for field in FIELDS if field != "status")


def materialize_observation(wire: Mapping[str, object]) -> dict[str, object]:
    """Derive status and return the v1-shaped document the v1 validator accepts."""
    if not isinstance(wire, Mapping) or set(wire) != set(WIRE_FIELDS):
        raise ValueError("stage A v2 wire observation schema is invalid")
    abstained = all(wire[field] == ABSTENTION[field] for field in WIRE_FIELDS)
    document = {"status": "abstain" if abstained else "observed",
                **{field: wire[field] for field in WIRE_FIELDS}}
    validate_raw_observation(document)
    return document


def decode_wire_observation(raw_output: bytes) -> dict[str, object]:
    wire = _decode_raw(raw_output)
    materialize_observation(wire)  # type: ignore[arg-type]
    return dict(wire)  # type: ignore[call-overload]


def bind_observation_v2(*, packet_id: str, private_packet_sha256: str,
        adapter_projection_sha256: str, model_asset_sha256: str,
        prompt_schema_bundle_sha256: str,
        raw_output: bytes) -> dict[str, object]:
    if not isinstance(packet_id, str) or PACKET.fullmatch(packet_id) is None:
        raise ValueError("sparse-story packet ID is invalid")
    inputs = {"private_packet_sha256": private_packet_sha256,
              "adapter_projection_sha256": adapter_projection_sha256,
              "model_asset_sha256": model_asset_sha256,
              "prompt_schema_bundle_sha256": prompt_schema_bundle_sha256}
    _hashes(**inputs)
    wire = decode_wire_observation(raw_output)
    document = materialize_observation(wire)
    return {"schema_version": EVIDENCE_SCHEMA, "packet_id": packet_id,
        "inputs": {**inputs,
                   "raw_output_sha256": hashlib.sha256(raw_output).hexdigest()},
        "wire_schema_version": WIRE_SCHEMA, "wire_observation": wire,
        "derived_status": document["status"],
        "status_provenance": STATUS_PROVENANCE,
        "event_class": derive_event_class(document),
        "privacy": dict(PRIVACY), "authority": dict(AUTHORITY)}


def validate_bound_observation_v2(document: Mapping[str, object], **inputs) -> None:
    if document != bind_observation_v2(**inputs):
        raise ValueError("stage A v2 evidence must exactly derive from inputs")

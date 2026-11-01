"""Closed two-question Stage A Qwen pilot binder, without model authority."""
from __future__ import annotations
import json


def _decode(raw: bytes, field: str, allowed: set[str]) -> str:
    if not isinstance(raw, bytes) or not raw or len(raw) > 65_536:
        raise ValueError('raw observation bytes invalid')
    def reject_constant(_):
        raise ValueError('nonfinite JSON value')
    def closed(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=closed,
                           parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError('malformed JSON') from error
    if type(value) is not dict or set(value) != {field} or type(value[field]) is not str or value[field] not in allowed:
        raise ValueError('closed observation invalid')
    return value[field]


def bind_narrow_center(relation_raw: bytes, artifact_raw: bytes) -> str:
    """Artifact priority; uncertainty abstains; no confidence or timing claim."""
    relation = _decode(relation_raw, 'center_relation', {'same', 'changed', 'unclear'})
    artifact = _decode(artifact_raw, 'capture_artifact', {'present', 'absent', 'unclear'})
    if artifact == 'present':
        return 'capture_artifact'
    if artifact == 'unclear' or relation == 'unclear':
        return 'abstain'
    return 'story_change' if relation == 'changed' else 'no_semantic_change'

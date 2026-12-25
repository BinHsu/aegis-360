#!/usr/bin/env python3
"""Held-out factorial truth mapping. Hash this file before any image exists.

The expected fields come from generation parameters. They are not model
opinions. The derived class is the existing binder applied to that vector,
and it must match the design table in
docs/design/stage-a-factorial-heldout-v1.md.
"""

from __future__ import annotations

from pathlib import Path
import sys


REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from aegis360.sparse_story_semantics import FIELDS, derive_event_class


# Reserved sprite ink. Background paints must never use it.
SPRITE_KEY_R = 255
SPRITE_KEY_G = 0
SPRITE_KEY_B_MIN = 160

DISPLACEMENT_TOLERANCE_PX = 2.0
REPLACED_FRACTION_TOLERANCE = 0.02

REPLACED_FRACTION_DEFINITION = (
    'replaced_fraction is the fraction of pixels outside the sprite color '
    'key in both the early and the late image whose 8-bit RGB differs. The '
    'denominator is the count of pixels outside the sprite color key in both '
    'images. Sprite-key pixels (r==255, g==0, b>=160) are excluded. The '
    'generator paints that fraction as a row-major prefix of those pixels '
    'inside each 480x270 tile, so identical tiles stay identical. Absolute '
    'tolerance versus params.replaced_fraction is 0.02. Displacement '
    'tolerance is 2 px on the sprite-key centroid and on the sprite-key '
    'bounding-box origin, measured in tile-local pixels. Positive shift_px '
    'moves the foreground toward larger image x (right).'
)

VIEWPOINT_POLICY = (
    'policy_dependent: ADR 0012 item 3. An unchanged foreground anchor '
    'supports viewpoint_change absent even if the background is replaced. '
    'A moved foreground leaves no stable anchor, so viewpoint_change stays '
    'unclear. A viewpoint disagreement cannot count for or against H1/H2.'
)

ACTIVITY_POLICY = (
    'Pure translation does not change activity_relation or '
    'anonymous_participant_configuration (ADR 0012 item 2). Background '
    'replacement is setting_relation, not activity.'
)

TRANSITION_POLICY = (
    'transition_support is supports only when the background is replaced, '
    'because that is a setting change the two frames show; otherwise '
    'insufficient.'
)

EXPOSURE_POLICY = (
    'exposure_or_palette_change and capture_or_projection_artifact stay '
    'absent: the replacement is a different scene pattern in a region of '
    'the tile, not a global regrade and not a projection defect.'
)

# Design table: frozen expected class from the existing binder.
CELL_CLASS = {
    'F0B0': 'no_semantic_change',
    'F1B0': 'no_semantic_change',
    'F0B1': 'story_change',
    'F1B1': 'abstain',
}


def sprite_key(pixel) -> bool:
    red, green, blue = pixel[:3]
    return (red == SPRITE_KEY_R and green == SPRITE_KEY_G
            and blue >= SPRITE_KEY_B_MIN)


def build_expectation(shift_px: int, background_replaced: bool) -> dict:
    """Map one case's parameters to the pre-registered field vector."""
    if type(shift_px) is not int:
        raise TypeError('shift_px must be an int')
    if type(background_replaced) is not bool:
        raise TypeError('background_replaced must be a bool')
    foreground = 'present' if abs(shift_px) > 0 else 'absent'
    setting = 'changed' if background_replaced else 'same'
    # Moved foreground: no stable anchor. Unmoved foreground: anchor holds.
    viewpoint = 'unclear' if abs(shift_px) > 0 else 'absent'
    transition = 'supports' if background_replaced else 'insufficient'
    values = {
        'status': 'observed',
        'early_state_coherence': 'observed',
        'late_state_coherence': 'observed',
        'activity_relation': 'same',
        'setting_relation': setting,
        'anonymous_participant_configuration': 'same',
        'transition_support': transition,
        'viewpoint_change': viewpoint,
        'foreground_rearrangement': foreground,
        'exposure_or_palette_change': 'absent',
        'capture_or_projection_artifact': 'absent',
    }
    if set(values) != set(FIELDS):
        raise RuntimeError('raw observation fields drifted')
    raw = {field: values[field] for field in FIELDS}
    derived = derive_event_class(raw)
    cell = f"F{1 if abs(shift_px) > 0 else 0}B{1 if background_replaced else 0}"
    if derived != CELL_CLASS[cell]:
        raise RuntimeError(
            f'binder class {derived} does not match design cell {cell} '
            f'({CELL_CLASS[cell]})'
        )
    return {
        'cell': cell,
        'foreground_rearrangement': foreground,
        'setting_relation': setting,
        'viewpoint_change': viewpoint,
        'viewpoint_basis': 'policy_dependent',
        'transition_support': transition,
        'activity_relation': 'same',
        'anonymous_participant_configuration': 'same',
        'exposure_or_palette_change': 'absent',
        'capture_or_projection_artifact': 'absent',
        'expected_class': derived,
        'class_source': 'existing_binder_derive_event_class',
        'status': 'observed',
        'raw_observation': raw,
        'policy': {
            'viewpoint': VIEWPOINT_POLICY,
            'activity': ACTIVITY_POLICY,
            'transition': TRANSITION_POLICY,
            'exposure': EXPOSURE_POLICY,
            'replaced_fraction': REPLACED_FRACTION_DEFINITION,
        },
    }

"""Invalid guided abstention cannot be reported as an operational observation."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from run_stage_a_prompt_v2_sensitivity import parse_validated_observation  # noqa: E402


class StageAPromptRunnerValidationTest(unittest.TestCase):
    def test_noncanonical_abstention_is_rejected(self) -> None:
        bad = {
            'status': 'abstain', 'early_state_coherence': 'unclear',
            'late_state_coherence': 'unclear', 'activity_relation': 'same',
            'setting_relation': 'same', 'anonymous_participant_configuration': 'same',
            'transition_support': 'supports', 'viewpoint_change': 'absent',
            'foreground_rearrangement': 'absent', 'exposure_or_palette_change': 'absent',
            'capture_or_projection_artifact': 'absent',
        }
        observation, event_class, error = parse_validated_observation(
            json.dumps(bad).encode())
        self.assertIsNone(observation)
        self.assertIsNone(event_class)
        self.assertIn('canonical', error)


if __name__ == '__main__':
    unittest.main()

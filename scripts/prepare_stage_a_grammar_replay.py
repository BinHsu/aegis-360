#!/usr/bin/env python3
"""Prepare a deterministic model-free matrix from the frozen observation contract."""
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_semantics import ABSTENTION, FIELDS, VALUES, validate_raw_observation


def main():
    root = Path('/Volumes/T7/aegis-360-items/build/stage-a-grammar-replay-v1/evidence')
    root.mkdir(mode=0o700)
    cases = []

    def add(name, document, text=None):
        try:
            validate_raw_observation(document)
            valid = True
        except ValueError:
            valid = False
        cases.append({'name': name, 'text': text or json.dumps(document, indent=2), 'expected': valid})

    add('canonical_abstention', dict(ABSTENTION))
    observed = {**ABSTENTION, 'status': 'observed'}
    add('observed_all_unclear', observed)
    for field in FIELDS:
        if field != 'status':
            for value in sorted(VALUES[field]):
                add('observed_' + field + '_' + value, {**observed, field: value})
                if value != ABSTENTION[field]:
                    add('invalid_abstain_' + field + '_' + value, {**ABSTENTION, field: value})
    for field in FIELDS:
        missing = dict(observed)
        del missing[field]
        add('missing_' + field, missing)
    add('extra_field', {**observed, 'extra': 'forbidden'})
    add('invalid_status', {**observed, 'status': 'other'})
    add('wrong_type', {**observed, 'activity_relation': 1})
    bad = Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen8b-controls-v1/runs/static/first/stdout.bin').read_text()
    add('exact_failed_8b_stdout', json.loads(bad), bad)
    (root / 'cases.json').write_text(json.dumps(cases, indent=2) + '\n')
    print(f'{len(cases)} frozen replay cases; no model calls')


if __name__ == '__main__':
    main()

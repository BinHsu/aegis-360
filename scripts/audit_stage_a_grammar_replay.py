#!/usr/bin/env python3
"""Compare native token replay and exhaustive finite parsed-object language."""
import itertools
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_semantics import FIELDS, VALUES, validate_raw_observation


def accepts(schema, document):
    if 'anyOf' in schema:
        return any(accepts(branch, document) for branch in schema['anyOf'])
    if set(document) != set(schema['required']):
        return False
    for field, rule in schema['properties'].items():
        value = document[field]
        if 'const' in rule and value != rule['const']:
            return False
        if 'enum' in rule and value not in rule['enum']:
            return False
    return True


def validate_results(cases, result):
    rows = result['results']
    actual = {(row['schema'], row['case']): row['accepted'] for row in rows}
    if len(actual) != 2 * len(cases) or len(rows) != len(actual):
        raise ValueError('missing or duplicate replay cases')
    for case in cases:
        document = json.loads(case['text'])
        original_expected = (isinstance(document, dict) and set(document) == set(FIELDS)
                             and all(isinstance(document[f], str) and document[f] in VALUES[f]
                                     for f in FIELDS))
        if actual[('original', case['name'])] != original_expected:
            raise ValueError('original structural mismatch: ' + case['name'])
        if actual[('compiled', case['name'])] != case['expected']:
            raise ValueError('compiled replay mismatch: ' + case['name'])
        if case['expected'] and not actual[('original', case['name'])]:
            raise ValueError('original valid case failed: ' + case['name'])
    if not actual[('original', 'exact_failed_8b_stdout')]:
        raise ValueError('old defect not reproduced')
    compiled = json.loads(result['compiled_schema'])
    count = 0
    valid_count = 0
    for values in itertools.product(*(sorted(VALUES[field]) for field in FIELDS)):
        document = dict(zip(FIELDS, values))
        try:
            validate_raw_observation(document)
            valid = True
        except ValueError:
            valid = False
        if accepts(compiled, document) != valid:
            raise ValueError('parsed language differs from binder')
        count += 1
        valid_count += valid
    return {'state': 'pass', 'native_replays': len(rows), 'compiled_cases': len(cases),
              'finite_objects_compared': count, 'valid_objects': valid_count,
              'old_invalid_stdout_accepted': actual[('original', 'exact_failed_8b_stdout')],
              'new_invalid_stdout_rejected': not actual[('compiled', 'exact_failed_8b_stdout')],
              'scope': 'Model-free grammar correctness only; no semantic accuracy or Stage A passage.'}


def main():
    root = Path('/Volumes/T7/aegis-360-items/build/stage-a-grammar-replay-v3/evidence')
    cases = json.loads((root / 'cases.json').read_text())
    result = json.loads((root / 'result.json').read_text())
    report = validate_results(cases, result)
    (root / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()

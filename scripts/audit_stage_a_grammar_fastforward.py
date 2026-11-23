#!/usr/bin/env python3
"""Audit actual fast-forward receipts without claiming model/KV-cache coverage."""
import json
import sys
from pathlib import Path


def main():
    root = Path('/Volumes/T7/aegis-360-items/build/stage-a-grammar-fastforward-v1/evidence')
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
    from aegis360.sparse_story_semantics import FIELDS, VALUES
    if sys.argv[1:]:
        if sys.argv[1:] != ['v2']:
            raise ValueError('unknown evidence version')
        root = root.parent / 'evidence-v2'
    cases = json.loads((root / 'cases.json').read_text())
    result = json.loads((root / 'result.json').read_text())
    rows = result['results']
    actual = {(r['schema'], r['mode'], r['case']): r for r in rows}
    if len(rows) != 4 * len(cases) or len(actual) != len(rows):
        raise ValueError('missing or duplicate fast-forward cases')
    for mode in ('ascii', 'suffix_bpe'):
        for case in cases:
            doc = json.loads(case['text'])
            old_expected = (isinstance(doc, dict) and set(doc) == set(FIELDS) and all(isinstance(doc[f], str) and doc[f] in VALUES[f] for f in FIELDS))
            if actual[('original', mode, case['name'])]['accepted'] != old_expected:
                raise ValueError('old structural rejection mismatch')
            row = actual[('compiled', mode, case['name'])]
            if row['accepted'] != case['expected']:
                raise ValueError('compiled mismatch: ' + mode + '/' + case['name'])
            if case['expected']:
                if not row['terminated'] or row['emitted_text'] != case['text'] or row['forced_tokens'] <= 0:
                    raise ValueError('valid case did not exercise fast-forward')
                if not actual[('original', mode, case['name'])]['accepted']:
                    raise ValueError('old valid case failed')
        if not actual[('original', mode, 'exact_failed_8b_stdout')]['accepted']:
            raise ValueError('old defect not reproduced with fast-forward')
    report = {'state': 'pass', 'native_replays': len(rows), 'cases': len(cases),
              'modes': ['ascii', 'suffix_bpe'],
              'scope': 'Grammar fast-forward token emission only; no model logits, KV-cache or semantic coverage.'}
    (root / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()

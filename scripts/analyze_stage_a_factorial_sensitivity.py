#!/usr/bin/env python3
"""Offline counterfactual binder analysis; never rescore the frozen audit."""
import hashlib
import itertools
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'src'))
from aegis360.sparse_story_semantics import derive_event_class


def analyze(audit):
    cases = {}
    for name, case in audit['cases'].items():
        fields = sorted(case['field_mismatches'])
        trials = []
        matching = []
        for size in range(len(fields)+1):
            for changed in itertools.combinations(fields, size):
                raw = dict(case['raw'])
                for key in changed:
                    raw[key] = case['field_mismatches'][key]['expected']
                derived = derive_event_class(raw)
                trials.append(dict(replaced_fields=list(changed),derived_class=derived))
                if derived == case['expected_class']:
                    matching.append(set(changed))
        minimal = [sorted(s) for s in matching if not any(t < s for t in matching)]
        cases[name] = dict(original_class=case['observed_class'],
            target_class=case['expected_class'], original_gate_state=case['state'],
            minimal_counterfactual_sets_for_target=minimal,trials=trials)
    return dict(scope='Hypothetical substitutions of author values into disputed fields only; not labels, predictions or passage',
                frozen_gate_state=audit['state'],local_model_calls=0,cases=cases)


def main():
    audit_path = REPO/'docs/experiments/stage-a-factorial-blind-result-542.json'
    freeze_path = REPO/'docs/experiments/stage-a-foreground-factorial-freeze-v1.json'
    audit_bytes = audit_path.read_bytes()
    audit = json.loads(audit_bytes)
    freeze = json.loads(freeze_path.read_text())
    sha = lambda data: hashlib.sha256(data).hexdigest()
    if sha(freeze_path.read_bytes()) != audit['freeze_sha256']:
        raise ValueError('freeze changed')
    if sha((REPO/'src/aegis360/sparse_story_semantics.py').read_bytes()) != freeze['binder_sha256']:
        raise ValueError('binder changed')
    result = analyze(audit)
    result.update(audit_sha256=sha(audit_bytes),binder_sha256=freeze['binder_sha256'])
    if audit_path.read_bytes() != audit_bytes:
        raise ValueError('audit changed during analysis')
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__ == '__main__':
    main()

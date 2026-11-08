#!/usr/bin/env python3
"""Two bounded runs on the frozen independently reviewed fresh positive."""

import hashlib
import sys

import run_stage_a_qwen_crossview_pilot_one as pilot


EXPECTED = {
    'case-02': {
        'request.json': 'c2b10060d071517e71f9d4f12ba0b2dc80834298163971167c1241f754e6d2ae',
        'result.json': '7fa7ad461a3cd1ff11459aa412e847d71c4df103401958cfca8b762191639d94',
    },
    'case-03': {
        'request.json': 'f1bd5abcbe05c2855ea09dc8c72d8c366a05f129a811ebe2def53bc89f748298',
        'result.json': '983f561ecc9ec7bafe5a7bfa429ddcb95176cad5ddca6e6107331513a004aa7d',
    },
}


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in EXPECTED or sys.argv[2] not in ('first', 'repeat'):
        raise SystemExit('usage: run_stage_a_qwen_goes_positive.py case-02|case-03 first|repeat')
    case, serial = sys.argv[1:]
    source = pilot.ROOT / 'build/stage-a-goes-qwen-input-v1' / case
    for name, expected in EXPECTED[case].items():
        if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected:
            raise SystemExit('frozen input changed: ' + name)
    pilot.STAGE = pilot.ROOT / 'build/stage-a-qwen-goes-positive-results-v1'
    pilot.SOURCES = {case: 'stage-a-goes-qwen-input-v1/' + case}
    sys.argv[:] = [sys.argv[0], 'relation', case, serial]
    return pilot.main()


if __name__ == '__main__':
    raise SystemExit(main())

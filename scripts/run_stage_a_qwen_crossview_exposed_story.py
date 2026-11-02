#!/usr/bin/env python3
"""One-shot exposed story-positive diagnostic with the frozen cross-view prompt."""

import hashlib
import sys

import run_stage_a_qwen_crossview_pilot_one as pilot


SOURCE = pilot.ROOT / 'build/stage-a-qwen-narrow-pilot-input-v1/case-03'
EXPECTED = {
    'result.json': 'ba3c2f687c81070c77b02275d7f898be09b1a632b7f5ee28d0f726a791e5cd0a',
    'request.json': '5e6f5b0389b832dc7e20401832a60459f0f480769f0d67878ee0cc5da3443511',
}


def main() -> int:
    if len(sys.argv) != 1:
        raise SystemExit('this is one fixed diagnostic; no arguments')
    for name, expected in EXPECTED.items():
        if hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f'frozen source changed: {name}')
    pilot.STAGE = pilot.ROOT / 'build/stage-a-qwen-crossview-exposed-story-v1'
    pilot.SOURCES = {'case-03': 'stage-a-qwen-narrow-pilot-input-v1/case-03'}
    sys.argv[:] = [sys.argv[0], 'relation', 'case-03', 'first']
    return pilot.main()


if __name__ == '__main__':
    raise SystemExit(main())

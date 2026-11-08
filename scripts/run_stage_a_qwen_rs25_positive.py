#!/usr/bin/env python3
"""Two bounded runs on the frozen independently reviewed fresh positive."""

import hashlib
import sys

import run_stage_a_qwen_crossview_pilot_one as pilot


SOURCE = pilot.ROOT / 'build/stage-a-rs25-qwen-input-v1/case-02'
EXPECTED = {
    'request.json': '41e2af5eab34ff0f1d685a4bae9d73fcc9aa7f406c1b0aa5e6e853bd31550055',
    'result.json': '9016a8236aa6dcee16c2e8fc367978816855a5768ebd31740da1f61f4fb6d3be',
}


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ('first', 'repeat'):
        raise SystemExit('usage: run_stage_a_qwen_rs25_positive.py first|repeat')
    serial = sys.argv[1]
    for name, expected in EXPECTED.items():
        if hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() != expected:
            raise SystemExit('frozen input changed: ' + name)
    pilot.STAGE = pilot.ROOT / 'build/stage-a-qwen-rs25-positive-results-v1'
    pilot.SOURCES = {'case-02': 'stage-a-rs25-qwen-input-v1/case-02'}
    sys.argv[:] = [sys.argv[0], 'relation', 'case-02', serial]
    return pilot.main()


if __name__ == '__main__':
    raise SystemExit(main())

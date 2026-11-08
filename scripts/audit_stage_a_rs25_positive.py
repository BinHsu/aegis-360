#!/usr/bin/env python3
"""Independently audit the fresh RS-25 positive and two local Qwen runs."""

import hashlib
import json
from pathlib import Path
from PIL import Image


ROOT = Path('/Volumes/T7/aegis-360-items/build')
SEARCH = ROOT / 'stage-a-rs25-fresh-positive-v1'
INPUT = ROOT / 'stage-a-rs25-qwen-input-v2/case-02'
RUNS = ROOT / 'stage-a-qwen-rs25-positive-results-v2'
EXPECTED_KEY = 'b918eaf0c06c6e585a326427f3f85607fd6ac6d6c5b0214cf20f25a9da44872d'
EXPECTED_ASSESSMENT = '3c1a61992dd3f489d4cc66f0df76fab8028702231385dc5ac198f36b8edf5a32'
EXPECTED_REQUEST = '41e2af5eab34ff0f1d685a4bae9d73fcc9aa7f406c1b0aa5e6e853bd31550055'
EXPECTED_PROMPT = '94531e07dbc80a6c69bc1d1d819d1ff512a3a541f80a6800383da9450086ad5a'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    assert sha(SEARCH / 'hidden-key.json') == EXPECTED_KEY
    assert sha(SEARCH / 'local-assessment.json') == EXPECTED_ASSESSMENT
    assert sha(INPUT / 'request.json') == EXPECTED_REQUEST
    assert json.loads((SEARCH / 'local-assessment.json').read_text())['labels']['case-02']['status'] == 'supported'
    grok = json.loads((SEARCH / 'case-02-grok-run-v1/result.json').read_text())
    assert grok['state'] == 'complete' and not grok['tool_seen'] and grok['stop_reason'] == 'end_turn'
    text = grok['response_text'].strip()
    if text.startswith('```json') and text.endswith('```'):
        text = text[7:-3].strip()
    verdict = json.loads(text)
    assert verdict['status'] == 'supported'
    source = json.loads((INPUT / 'result.json').read_text())
    assert source['state'] == 'pass' and len(source['image_sha256s']) == 6
    paths = sorted((INPUT / 'bundle').rglob('*.png'))
    assert len(paths) == 6
    for path, expected in zip(paths, source['image_sha256s']):
        assert sha(path) == expected
        with Image.open(path) as im:
            assert im.format == 'PNG' and im.size == (960, 540) and im.mode == 'RGB'
    outputs = []
    for serial in ('first', 'repeat'):
        folder = RUNS / serial / 'case-02' / 'relation'
        result = json.loads((folder / 'result.json').read_text())
        assert result['state'] == 'observed' and result['exit_code'] == 0
        assert result['stop_reason'] is None and result['unexecuted_invocations'] == 0
        assert result['observation'] == {'center_relation': 'same'}
        assert result['input_sha256s'] == source['image_sha256s']
        assert result['prompt_manifest_sha256'] == EXPECTED_PROMPT
        assert sha(folder / 'request.json') == result['request_sha256']
        assert sha(folder / 'stdout.bin') == result['output_sha256']
        assert (folder / 'stderr.bin').stat().st_size == 0
        assert isinstance(json.loads((folder / 'choice-trace.json').read_text())['choices'], list)
        metrics = json.loads((folder / 'stage-a-guided-metrics.json').read_text())
        assert all(isinstance(metrics[k], int) and metrics[k] >= 0 for k in
                   ('peak_active_bytes', 'final_active_bytes', 'final_cache_bytes'))
        outputs.append(result['output_sha256'])
        print(serial, result['observation'], result['elapsed_seconds'],
              result['peak_sampled_rss_bytes'], result['swap_rise_bytes'])
    assert outputs[0] == outputs[1]
    failed = json.loads((ROOT / 'stage-a-qwen-rs25-positive-results-v1/first/case-02/relation/result.json').read_text())
    assert failed['state'] == 'operational_fail' and failed['observation'] is None
    print('audit passed; v1 image-size failure excluded; two identical valid same-activity observations')


if __name__ == '__main__':
    main()

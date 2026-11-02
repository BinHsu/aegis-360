#!/usr/bin/env python3
"""Freeze the two exposed Skiing artifact images as a closed Qwen request."""

import hashlib
import json
from pathlib import Path
import sys

from PIL import Image


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_runner_contract import (  # noqa: E402
    canonical_adapter_request_shape_bytes, validate_adapter_request_shape,
)

ROOT = Path('/Volumes/T7/aegis-360-items')
SOURCE = ROOT / 'build/stage-a-qwen-crossview-exposed-artifact-input-v1'
DEST = ROOT / 'build/stage-a-qwen-artifact-presence-real-input-v1'
TEMPLATE = ROOT / 'build/stage-a-guided-sensitivity-static-v1/request.json'
EXPECTED = {
    'before.png': '6fa91e1b3cb05e65c634425a802852eaee1e722ef115805ca566923513aff6fa',
    'after.png': '178e44ef35ed0103a26f06279798c2d1e41ff8811d5dc8747e41e54a421958f7',
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if DEST.exists():
        raise SystemExit('real diagnostic input exists')
    source_manifest = json.loads((SOURCE / 'render-manifest.json').read_text())
    if {x['name']: x['sha256'] for x in source_manifest['images']} != EXPECTED:
        raise SystemExit('render manifest changed')
    for name, digest in EXPECTED.items():
        if sha(SOURCE / name) != digest:
            raise SystemExit('rendered image changed')
    request = json.loads(TEMPLATE.read_text())
    old = request['packet_id']
    new = 'packet-' + '7' * 20
    request['packet_id'] = new
    request['projection']['packet_id'] = new
    for row, media in zip(request['projection']['rows'], request['media'], strict=True):
        row['media_ref'] = row['media_ref'].replace(old, new)
        media['media_ref'] = media['media_ref'].replace(old, new)
        media['path'] = media['path'].replace(old, new)
    validate_adapter_request_shape(request)
    bundle = DEST / 'bundle'
    bundle.mkdir(parents=True)
    (DEST / 'request.json').write_bytes(canonical_adapter_request_shape_bytes(request))
    image_hashes = []
    rows = []
    for index, media in enumerate(request['media']):
        name = 'before.png' if index < 3 else 'after.png'
        with Image.open(SOURCE / name) as image:
            if image.format != 'PNG' or image.size != (640, 360):
                raise SystemExit('source image shape changed')
            resized = image.convert('RGB').resize((960, 540), Image.Resampling.LANCZOS)
        path = bundle / media['path']
        path.parent.mkdir(parents=True, exist_ok=True)
        resized.save(path, format='PNG')
        path.chmod(0o444)
        image_hashes.append(sha(path))
        rows.append({'source_name': name, 'source_sha256': EXPECTED[name],
                     'copy_path': media['path'], 'copy_sha256': image_hashes[-1]})
    if len(set(image_hashes[:3])) != 1 or len(set(image_hashes[3:])) != 1:
        raise SystemExit('repeat rows differ')
    (DEST / 'result.json').write_text(json.dumps({'state': 'pass',
        'image_sha256s': image_hashes, 'scope': 'exposed_skiing_artifact_presence_pair'},
        indent=2, sort_keys=True))
    (DEST / 'input-manifest.json').write_text(json.dumps({'rows': rows,
        'resampling': 'Pillow-12.2.0-Lanczos-640x360-to-960x540'},
        indent=2, sort_keys=True))
    print(json.dumps({'source_sha256s': EXPECTED, 'copy_sha256s': image_hashes,
                      'request_sha256': sha(DEST / 'request.json')}, sort_keys=True))


if __name__ == '__main__':
    main()

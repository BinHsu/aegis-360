#!/usr/bin/env python3
"""Freeze synthetic six-row controls; no model calls or network acquisition."""
import hashlib
import io
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageEnhance
import PIL

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / 'src')]
from tests.test_sparse_story_projection import SparseStoryProjectionTests
from aegis360.sparse_story_media_tree import publish_sanitized_bundle

ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-qwen-six-row-cache-controls-v1'
EXPECTED = {'static': 'no_semantic_change', 'rotation': 'no_semantic_change',
            'scene': 'story_change', 'artifact': 'capture_artifact', 'palette': 'abstain'}


def scene(indoor=False):
    image = Image.new('RGB', (960, 540))
    for tile in range(4):
        part = Image.new('RGB', (480, 270), '#c5c6d8')
        d = ImageDraw.Draw(part)
        d.rectangle((0, 180, 480, 270), fill='#809480')
        if indoor:
            d.line((0, 0, 50, 180, 430, 180, 480, 0), fill='#48505a', width=4)
            d.rectangle((105, 125, 325, 210), fill='#997a60', outline='#48505a', width=3)
            d.rectangle((125, 100, 305, 160), fill='#997a60', outline='#48505a', width=3)
            d.line((215, 103, 215, 160), fill='#48505a', width=3)
            d.rectangle((340, 25, 410, 175), fill='#c9bf99', outline='#48505a', width=3)
            for y in (55, 95, 135):
                d.line((340, y, 410, y), fill='#48505a', width=3)
                for x in range(350, 405, 10):
                    d.rectangle((x, y-25, x+6, y-2), fill='#997a60')
            d.line((65, 130, 65, 220), fill='#48505a', width=4)
            d.polygon(((40, 130), (90, 130), (80, 90), (50, 90)), fill='#c9bf99')
        else:
            d.rectangle((115, 90, 300, 220), fill='#c9bf99', outline='#48505a', width=3)
            d.polygon(((95, 90), (207, 20), (320, 90)), fill='#997a60', outline='#48505a')
            d.rectangle((180, 150, 230, 220), fill='#997a60', outline='#48505a', width=3)
            for x in (135, 250):
                d.rectangle((x, 115, x+30, 150), fill='#c5c6d8', outline='#48505a', width=3)
            d.rectangle((370, 125, 382, 225), fill='#997a60')
            d.ellipse((330, 35, 425, 150), fill='#809480', outline='#48505a', width=3)
            d.polygon(((180, 220), (230, 220), (275, 270), (140, 270)), fill='#997a60')
        # Small stable view-specific object; no labels or text.
        d.ellipse((15+tile*5, 230, 35+tile*5, 245), fill='#48505a')
        image.paste(part, ((tile % 2)*480, (tile // 2)*270))
    return image


def main():
    if PIL.__version__ != '12.2.0' or not ROOT.is_dir():
        raise SystemExit('Pinned Pillow or external data root unavailable')
    STAGE.mkdir()
    before = scene(True)
    rotation = Image.new('RGB', before.size)
    for target in range(4):
        source = (target+1) % 4
        rotation.paste(before.crop(((source%2)*480, (source//2)*270,
                                    (source%2+1)*480, (source//2+1)*270)),
                       ((target%2)*480, (target//2)*270))
    artifact = before.copy()
    ImageDraw.Draw(artifact).rectangle((200, 0, 260, 539), fill='black')
    afters = {'static': before, 'rotation': rotation, 'scene': scene(False),
              'artifact': artifact, 'palette': ImageEnhance.Color(before).enhance(0)}
    packets, hashes, index = SparseStoryProjectionTests().build(1)
    gate = dict(index=index, private_packets=packets,
                ordered_private_packet_sha256s=hashes, salt_hex='5'*64)
    manifest = {'schema_version': 'aegis360.six-row-controls.v1', 'cases': []}
    for name, after in afters.items():
        stage = STAGE/name; stage.mkdir()
        (stage/'raw').mkdir()
        payloads = []
        for n, row in enumerate(index['packets'][0]['projection']['rows']):
            stream = io.BytesIO()
            (before if n < 3 else after).save(stream, format='PNG')
            (stage/'raw'/f'row-{n+1:02d}.png').write_bytes(stream.getvalue())
            payloads.append((row['media_ref'], stream.getvalue()))
        raw = publish_sanitized_bundle(**gate, payloads=payloads, destination=stage/'bundle')
        (stage/'media-result.json').write_bytes(raw)
        (stage/'private-input.json').write_text(json.dumps(gate, sort_keys=True)+'\n')
        image_hashes = [hashlib.sha256((stage/'bundle'/ref).read_bytes()).hexdigest()
                        for ref, _ in payloads]
        manifest['cases'].append({'case':name, 'expected':EXPECTED[name],
            'image_sha256s':image_hashes, 'media_result_sha256':hashlib.sha256(raw).hexdigest(),
            'private_input_sha256':hashlib.sha256((stage/'private-input.json').read_bytes()).hexdigest()})
    (STAGE/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'state':'prepared', 'cases':len(manifest['cases']),
        'manifest_sha256':hashlib.sha256((STAGE/'manifest.json').read_bytes()).hexdigest()}))

if __name__ == '__main__':
    main()

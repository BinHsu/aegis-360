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
STAGE = ROOT / 'build/stage-a-qwen-row-role-controls-v1'
EXPECTED = {'static': 'no_semantic_change', 'rotation': 'no_semantic_change',
            'scene': 'story_change', 'artifact': 'capture_artifact', 'palette': 'abstain'}


def scene(indoor=False):
    image = Image.new('RGB', (960, 540))
    for tile in range(4):
        part = Image.new('RGB', (480, 270), '#bccbd0')
        d = ImageDraw.Draw(part)
        # Background only: shelves/wall versus tree/garden. Shared palette.
        if indoor:
            d.rectangle((25, 10, 455, 150), fill='#cfb995', outline='#46565e', width=3)
            for y in (50, 95, 140):
                d.line((25, y, 455, y), fill='#46565e', width=4)
                for x in range(40, 450, 35):
                    d.rectangle((x, y-30, x+17, y-3), fill='#60876b')
        else:
            d.rectangle((0, 105, 479, 150), fill='#60876b')
            for x in (65, 390):
                d.rectangle((x-6, 55, x+6, 150), fill='#cfb995')
                d.ellipse((x-55, 5, x+55, 105), fill='#60876b', outline='#46565e', width=3)
        # Same horizon, floor, foreground desk and stationary anonymous figure.
        d.rectangle((0, 151, 479, 269), fill='#bccbd0')
        d.line((0, 151, 479, 151), fill='#46565e', width=3)
        d.ellipse((215, 157, 245, 187), fill='#46565e')
        d.rectangle((210, 184, 250, 222), fill='#46565e')
        d.line((218, 215, 205, 255), fill='#46565e', width=8)
        d.line((242, 215, 255, 255), fill='#46565e', width=8)
        d.rectangle((100, 207, 370, 222), fill='#cfb995', outline='#46565e', width=3)
        for x in (115, 355): d.rectangle((x, 220, x+8, 265), fill='#46565e')
        d.ellipse((120+tile*12, 195, 135+tile*12, 207), fill='#60876b')
        image.paste(part, ((tile % 2)*480, (tile // 2)*270))
    return image


def main():
    if PIL.__version__ != '12.2.0' or not ROOT.is_dir():
        raise SystemExit('Pinned Pillow or external data root unavailable')
    STAGE.mkdir()
    before = scene(True)
    after = scene(False)
    # Independently prove the declared unchanged foreground construction.
    for tile in range(4):
        box=((tile%2)*480,(tile//2)*270+151,(tile%2+1)*480,(tile//2+1)*270)
        assert before.crop(box).tobytes() == after.crop(box).tobytes()
    afters = {'static': before, 'scene': after}
    expected_fields = dict(status='observed', early_state_coherence='observed',
        late_state_coherence='observed', activity_relation='same', setting_relation='same',
        anonymous_participant_configuration='same', viewpoint_change='absent',
        foreground_rearrangement='absent', exposure_or_palette_change='absent',
        capture_or_projection_artifact='absent')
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
            'expected_fields':dict(expected_fields, **({'setting_relation':'changed', 'transition_support':'supports'} if name=='scene' else {})),
            'image_sha256s':image_hashes, 'media_result_sha256':hashlib.sha256(raw).hexdigest(),
            'private_input_sha256':hashlib.sha256((stage/'private-input.json').read_bytes()).hexdigest()})
    (STAGE/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'state':'prepared', 'cases':len(manifest['cases']),
        'manifest_sha256':hashlib.sha256((STAGE/'manifest.json').read_bytes()).hexdigest()}))

if __name__ == '__main__':
    main()

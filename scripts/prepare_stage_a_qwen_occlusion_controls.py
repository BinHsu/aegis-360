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
STAGE = ROOT / 'build/stage-a-qwen-occlusion-controls-v1'
EXPECTED = {'static': 'no_semantic_change', 'rotation': 'no_semantic_change',
            'scene': 'story_change', 'artifact': 'capture_artifact', 'palette': 'abstain'}


def foreground():
    rgba = Image.new('RGBA', (480, 270), (0,0,0,0))
    d = ImageDraw.Draw(rgba)
    ink='#394a58';wood='#c6ad82'
    d.ellipse((204, 35, 266, 97), fill=ink)
    d.polygon(((198,94),(272,94),(292,160),(178,160)), fill=ink)
    d.line((200,105,155,140), fill=ink, width=17)
    d.line((270,105,315,140), fill=ink, width=17)
    d.line((210,155,190,247), fill=ink, width=16)
    d.line((260,155,280,247), fill=ink, width=16)
    d.rectangle((75,145,405,169), fill=wood, outline=ink, width=3)
    for x in (90,382): d.rectangle((x,167,x+12,256), fill=ink)
    return rgba


def scene(indoor=False):
    image = Image.new('RGB', (960, 540))
    sprite = foreground()
    for tile in range(4):
        part = Image.new('RGB', (480, 270), '#c2d1d6')
        d = ImageDraw.Draw(part)
        if indoor:
            d.rectangle((15,8,465,240), fill='#c6ad82', outline='#394a58', width=4)
            for y in (65,120,175,230):
                d.line((15,y,465,y), fill='#394a58', width=5)
                for x in range(28,450,31):
                    d.rectangle((x,y-43,x+20,y-4),fill='#6b8b70')
        else:
            d.rectangle((0,190,479,240),fill='#6b8b70')
            for x in (85,235,390):
                d.rectangle((x-9,85,x+9,240),fill='#c6ad82')
                d.ellipse((x-67,10,x+67,145),fill='#6b8b70',outline='#394a58',width=3)
        d.line((0,240,479,240),fill='#394a58',width=3)
        part.paste(sprite,(0,0),sprite)
        image.paste(part,((tile%2)*480,(tile//2)*270))
    return image


def main():
    if PIL.__version__ != '12.2.0' or not ROOT.is_dir():
        raise SystemExit('Pinned Pillow or external data root unavailable')
    STAGE.mkdir()
    before = scene(True)
    after = scene(False)
    # Visible depth cue: a large opaque foreground mask occludes both backgrounds.
    sprite=foreground(); mask=sprite.getchannel('A')
    foreground_count=sum(v==255 for v in mask.getdata())
    assert foreground_count > 20000
    for tile in range(4):
        box=((tile%2)*480,(tile//2)*270,(tile%2+1)*480,(tile//2+1)*270)
        left=list(before.crop(box).getdata());right=list(after.crop(box).getdata())
        assert all(a==b for a,b,m in zip(left,right,mask.getdata()) if m==255)
        changed=[i for i,(a,b,m) in enumerate(zip(left,right,mask.getdata())) if a!=b and m==0]
        assert sum(i%480<175 for i in changed)>15000
        assert sum(i%480>295 for i in changed)>15000
    mask.save(STAGE/'foreground-mask.png')
    mask_hash=hashlib.sha256((STAGE/'foreground-mask.png').read_bytes()).hexdigest()
    afters = {'static': before, 'scene': after}
    expected_fields = dict(status='observed', early_state_coherence='observed',
        late_state_coherence='observed', activity_relation='same', setting_relation='same',
        anonymous_participant_configuration='same', viewpoint_change='absent',
        foreground_rearrangement='absent', exposure_or_palette_change='absent',
        capture_or_projection_artifact='absent')
    packets, hashes, index = SparseStoryProjectionTests().build(1)
    gate = dict(index=index, private_packets=packets,
                ordered_private_packet_sha256s=hashes, salt_hex='5'*64)
    manifest = {'schema_version': 'aegis360.six-row-controls.v1', 'foreground_mask_sha256':mask_hash, 'foreground_opaque_pixels_per_tile':foreground_count, 'cases': []}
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

#!/usr/bin/env python3
"""Derive a fixed-artwork foreground diagnostic; never overwrite old controls."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import PIL

REPO = Path(__file__).resolve().parents[1]
ROOT = Path('/Volumes/T7/aegis-360-items/build')
SOURCE = REPO / 'scripts/prepare_stage_a_qwen_occlusion_controls.py'
SOURCE_SHA = '805f00fb208c0fd6574f4eda6f4803c11523b449b2a968cd0bd6872e73168ab2'
OLD = ROOT / 'stage-a-qwen-occlusion-controls-v1'
DEST = ROOT / 'stage-a-foreground-factorial-v1'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def translate_foreground(background, sprite, dx=48):
    if background.size != (960, 540) or sprite.size != (480, 270):
        raise ValueError('unexpected geometry')
    bounds = sprite.getchannel('A').getbbox()
    if bounds is None or bounds[0] + dx < 0 or bounds[2] + dx > 480:
        raise ValueError('foreground translation would clip')
    result = background.copy()
    for tile in range(4):
        offset = ((tile % 2) * 480, (tile // 2) * 270)
        part = background.crop((offset[0], offset[1], offset[0]+480, offset[1]+270))
        part.paste(sprite, (dx, 0), sprite)
        result.paste(part, offset)
    return result


def main():
    if PIL.__version__ != '12.2.0' or sha(SOURCE.read_bytes()) != SOURCE_SHA:
        raise SystemExit('pinned dependency/source changed')
    if DEST.exists() or not ROOT.is_dir():
        raise SystemExit('destination exists or external storage unavailable')
    spec = importlib.util.spec_from_file_location('retained_artwork', SOURCE)
    art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    references = [OLD/'static/raw/row-01.png', OLD/'scene/raw/row-04.png']
    # Verify the retained generator reproduces BOTH originals exactly before any output.
    originals = [art.scene(True), art.scene(False)]
    reference_hashes = ['e001ed01ad9b1df5ea3ed28d0a5389a153de31a249d83b826799f9da75068c25',
                        '0477e207552d2daa6bdb1fb6ee1ffec4a8a67d3a9f6d60d767f704c6dccfb946']
    for image, path, digest in zip(originals, references, reference_hashes, strict=True):
        if sha(path.read_bytes()) != digest or png(image) != path.read_bytes():
            raise ValueError('original artwork byte reproduction failed')
    sprite = art.foreground()
    with patch.object(art, 'foreground', lambda: Image.new('RGBA', (480,270))):
        backgrounds = [art.scene(True), art.scene(False)]
    for background, original in zip(backgrounds, originals, strict=True):
        if translate_foreground(background, sprite, 0).tobytes() != original.tobytes():
            raise ValueError('layer reconstruction failed')
    shifted = [translate_foreground(bg, sprite) for bg in backgrounds]
    # Opaque arbitrary case names: the review request contains no factor/answer map.
    afters = {'A': shifted[1], 'B': originals[0], 'C': shifted[0], 'D': originals[1]}
    mapping = {'A': {'setting':'changed','foreground':'present'},
               'B': {'setting':'same','foreground':'absent'},
               'C': {'setting':'same','foreground':'present'},
               'D': {'setting':'changed','foreground':'absent'}}
    DEST.mkdir(mode=0o700)
    cases = []
    for case, after in afters.items():
        entry = {'case':case, 'construction':mapping[case], 'images':[]}
        for label, image in [('before', originals[0]), ('after',after)]:
            data = png(image);name = f'{case}-{label}.png'
            (DEST/name).write_bytes(data)
            entry['images'].append({'name':name,'bytes':len(data),'sha256':sha(data)})
        cases.append(entry)
    document = {'state':'prepared_not_semantically_validated','source_sha256':SOURCE_SHA,
        'generator_sha256':sha(Path(__file__).read_bytes()),'pillow':PIL.__version__,
        'reference_sha256s':reference_hashes,'originals_byte_identical':True,
        'translation_pixels':48,'clipping':False,'new_artwork':False,'cases':cases,
        'scope':'Foreground x setting factorial only; no viewpoint-positive or activity-change coverage.',
        'model_calls':0}
    (DEST/'construction.json').write_text(json.dumps(document,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'state':document['state'],'cases':len(cases),'output':str(DEST)}))


if __name__ == '__main__':
    main()

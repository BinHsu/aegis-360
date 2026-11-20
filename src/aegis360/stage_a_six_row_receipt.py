"""Validate processor coverage for the experimental six-image Qwen adapter.

This proves input representation, not semantic attention or Stage A acceptance.
"""
import re


def validate_receipt(receipt: dict, expected_hashes: list[str]) -> None:
    fields = {
        'schema_version', 'image_count', 'image_sha256s', 'image_grids_thw',
        'per_image_visual_tokens', 'visual_token_count', 'input_token_count',
        'pixel_tensor_shape', 'image_token_id', 'spatial_merge_size',
    }
    def positive(value):
        return type(value) is int and value > 0

    if (type(receipt) is not dict or set(receipt) != fields
            or receipt['schema_version'] != 'aegis360.stage-a-six-row-input-receipt.v1'
            or type(expected_hashes) is not list or len(expected_hashes) != 6
            or any(type(h) is not str or re.fullmatch('[0-9a-f]{64}', h) is None
                   for h in expected_hashes)
            or type(receipt['image_count']) is not int or receipt['image_count'] != 6
            or receipt['image_sha256s'] != expected_hashes):
        raise ValueError('six-row image identity mismatch')
    grids = receipt['image_grids_thw']
    merge = receipt['spatial_merge_size']
    counts = receipt['per_image_visual_tokens']
    if (not positive(merge) or type(grids) is not list or len(grids) != 6
            or any(type(g) is not list or len(g) != 3
                   or any(not positive(x) for x in g) for g in grids)
            or type(counts) is not list or len(counts) != 6
            or any(not positive(x) for x in counts)):
        raise ValueError('six-row grid coverage invalid')
    products = [g[0] * g[1] * g[2] for g in grids]
    if (any(p % (merge * merge) for p in products)
            or counts != [p // (merge * merge) for p in products]
            or not positive(receipt['visual_token_count'])
            or receipt['visual_token_count'] != sum(counts)
            or not positive(receipt['input_token_count'])
            or receipt['input_token_count'] < sum(counts)
            or not positive(receipt['image_token_id'])):
        raise ValueError('six-row visual token accounting invalid')
    shape = receipt['pixel_tensor_shape']
    if type(shape) is not list or not shape or any(not positive(x) for x in shape):
        raise ValueError('six-row pixel tensor shape invalid')

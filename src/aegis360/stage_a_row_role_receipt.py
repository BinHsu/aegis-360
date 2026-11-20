"""Closed prepared-token receipt for the role diagnostic, not semantic proof."""
from aegis360.sparse_story_projection import ROLES
from aegis360.stage_a_six_row_receipt import validate_receipt


def validate_role_receipt(role, image, prompt):
    validate_receipt(image, image['image_sha256s'])
    if (type(role) is not dict or set(role) != {'schema_version', 'decoded_prompt', 'roles', 'image_sha256s'}
            or role['schema_version'] != 'aegis360.row-role-receipt.v1'
            or role['roles'] != list(ROLES)
            or role['image_sha256s'] != image['image_sha256s']):
        raise ValueError('role/image mapping invalid')
    expected = '<|im_start|>system\n' + prompt + '<|im_end|>\n<|im_start|>user\nInspect the six ordered rows.'
    for index, (name, count) in enumerate(zip(ROLES, image['per_image_visual_tokens']), 1):
        expected += f'row_number: {index}, row_role: {name}<|vision_start|>'
        expected += '<|image_pad|>' * count + '<|vision_end|>'
    expected += '<|im_end|>\n<|im_start|>assistant\n'
    if role['decoded_prompt'] != expected:
        raise ValueError('prepared token sequence invalid')


def validate_fields(raw, expected):
    if not expected or any(k not in raw for k in expected):
        raise ValueError('invalid frozen field expectations')
    return all(raw[k] == v for k, v in expected.items())

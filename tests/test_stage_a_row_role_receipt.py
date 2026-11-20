import copy
import unittest
from aegis360.stage_a_row_role_receipt import validate_role_receipt, validate_fields
from aegis360.sparse_story_projection import ROLES
from tests.test_stage_a_six_row_receipt import SixRowReceiptTests


class RowRoleTests(unittest.TestCase):
    def setUp(self):
        fixture = SixRowReceiptTests(); fixture.setUp()
        self.image = fixture.receipt
        self.prompt = 'bounded observer'
        self.blocks = [f'row_number: {i}, row_role: {name}<|vision_start|>' + '<|image_pad|>'*160 + '<|vision_end|>' for i,name in enumerate(ROLES,1)]
        self.prefix = '<|im_start|>system\nbounded observer<|im_end|>\n<|im_start|>user\nInspect the six ordered rows.'
        self.suffix = '<|im_end|>\n<|im_start|>assistant\n'
        self.role = dict(schema_version='aegis360.row-role-receipt.v1', roles=list(ROLES), image_sha256s=fixture.hashes, decoded_prompt=self.prefix+''.join(self.blocks)+self.suffix)

    def test_exact_prepared_order(self):
        validate_role_receipt(self.role,self.image,self.prompt)

    def test_missing_swapped_and_shifted_labels_fail(self):
        original=self.role['decoded_prompt']
        for bad in (original.replace('row_number: 1, row_role: early_far',''),
                    self.prefix+''.join(reversed(self.blocks))+self.suffix,
                    original.replace('early_far','late_far'),
                    original.replace('<|image_pad|>','',1),
                    original.replace('bounded observer','helpful assistant'),
                    self.prefix+'<|vision_start|>'+''.join(self.blocks)+self.suffix):
            role=copy.deepcopy(self.role);role['decoded_prompt']=bad
            with self.assertRaisesRegex(ValueError,'prepared token'): validate_role_receipt(role,self.image,self.prompt)

    def test_wrong_hash_mapping_fails(self):
        self.role['image_sha256s']=list(reversed(self.role['image_sha256s']))
        with self.assertRaisesRegex(ValueError,'mapping'):validate_role_receipt(self.role,self.image,self.prompt)

    def test_field_miss_not_hidden_by_class_match(self):
        self.assertFalse(validate_fields({'viewpoint_change':'absent'}, {'viewpoint_change':'present'}))
        self.assertTrue(validate_fields({'viewpoint_change':'present','transition_support':'insufficient'}, {'viewpoint_change':'present'}))

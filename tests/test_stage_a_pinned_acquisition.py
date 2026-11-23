import copy
import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

SPEC=importlib.util.spec_from_file_location('acquisition',Path(__file__).resolve().parents[1]/'scripts/acquire_stage_a_pinned_model.py')
MODULE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MODULE)


class Response(io.BytesIO):
    url='https://huggingface.co/org/model/resolve/'+'a'*40+'/README.md'


class Opener:
    def __init__(self, data):self.data=data;self.calls=0
    def open(self, request, timeout):self.calls+=1;return Response(self.data)


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.data=Path(self.tmp.name).resolve()/'data';(self.data/'models').mkdir(parents=True)
        old=MODULE.DATA;MODULE.DATA=self.data;self.addCleanup(lambda:setattr(MODULE,'DATA',old))
        self.body=b'pinned public metadata\n';size=len(self.body)
        self.manifest=dict(schema_version='aegis360.pinned-public-model-acquisition.v1',source_repository='org/model',source_revision='a'*40,source_base_url='https://huggingface.co/org/model/resolve/'+'a'*40+'/',destination_root=str(self.data/'models/fixture'),files=[dict(name='README.md',bytes=size,git_blob_sha1=hashlib.sha1(b'blob '+str(size).encode()+b'\0'+self.body).hexdigest())],expected_total_bytes=size,max_total_download_bytes=1024,max_elapsed_seconds=30)

    def test_verified_bytes_published_and_existing_root_refused(self):
        opener=Opener(self.body);result=MODULE.acquire(self.manifest,opener)
        self.assertEqual(result['state'],'acquired_verified_bytes')
        self.assertEqual((self.data/'models/fixture/README.md').read_bytes(),self.body)
        with self.assertRaisesRegex(ValueError,'destination exists'):MODULE.acquire(self.manifest,opener)
        self.assertEqual(opener.calls,1)

    def test_corrupt_payload_is_retained_but_not_published(self):
        with self.assertRaisesRegex(ValueError,'content ID'):MODULE.acquire(self.manifest,Opener(b'x'*len(self.body)))
        self.assertFalse((self.data/'models/fixture/README.md').exists())
        self.assertTrue((self.data/'models/fixture/README.md.partial').exists())

    def test_oversized_body_stops_before_publication(self):
        with self.assertRaisesRegex(ValueError,'byte cap'):MODULE.acquire(self.manifest,Opener(self.body+b'x'))
        self.assertFalse((self.data/'models/fixture/README.md').exists())

    def test_source_destination_and_weight_hash_are_mandatory(self):
        for key,value in [('source_revision','main'),('destination_root','/tmp/escape'),('source_base_url','http://huggingface.co/')]:
            d=copy.deepcopy(self.manifest);d[key]=value
            with self.assertRaises(ValueError):MODULE.validate_manifest(d)
        d=copy.deepcopy(self.manifest);d['files'][0]['name']='model.safetensors'
        with self.assertRaisesRegex(ValueError,'SHA-256'):MODULE.validate_manifest(d)

    def test_redirect_policy_excludes_credentials_and_foreign_hosts(self):
        for url in ('http://huggingface.co/a','https://huggingface.co.evil.example/a','https://user:secret@huggingface.co/a','https://huggingface.co:444/a','file:///tmp/a'):
            self.assertFalse(MODULE.allowed_url(url))
        for url in ('https://huggingface.co/a','https://us.aws.cdn.hf.co/a','https://cas-bridge.xethub.hf.co/a'):
            self.assertTrue(MODULE.allowed_url(url))

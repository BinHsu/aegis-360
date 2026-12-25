"""The v2 wire contract: independent fields, derived status, honest provenance."""
import collections
import copy
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))
from aegis360.sparse_story_semantics import (
    ABSTENTION, FIELDS, VALUES, derive_event_class, validate_raw_observation)
from aegis360.stage_a_observation_v2 import (
    WIRE_FIELDS, bind_observation_v2, decode_wire_observation,
    materialize_observation, validate_bound_observation_v2)
from audit_stage_a_grammar_replay import accepts

COMPILED_V1 = ROOT / 'docs/experiments/stage-a-grammar-compiled-v1.json'
COMPILED_V2 = ROOT / 'docs/experiments/stage-a-grammar-compiled-v2.json'
PROMPT_V1 = ROOT / 'prompts/stage-a-visible-state-v1'
PROMPT_V2 = ROOT / 'prompts/stage-a-visible-state-v2'
ALL_WEAK = {field: ABSTENTION[field] for field in WIRE_FIELDS}


def documents(fields):
    for values in itertools.product(*(sorted(VALUES[field]) for field in fields)):
        yield dict(zip(fields, values))


def completions(schema, fields):
    """Accepted documents remaining after fixing each single field value."""
    counts = collections.Counter({(f, v): 0 for f in fields for v in VALUES[f]})
    for document in documents(fields):
        if accepts(schema, document):
            counts.update(document.items())
    return counts


def restricting_values(schema, fields):
    """Field values that remove any completion of the other fields."""
    size = 1
    for field in fields:
        size *= len(VALUES[field])
    return {key: count for key, count in completions(schema, fields).items()
            if count != size // len(VALUES[key[0]])}


class ObservationV2Tests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads(COMPILED_V2.read_text())

    def test_complete_finite_language_and_derivation(self):
        accepted = 0
        statuses = collections.Counter()
        for wire in documents(WIRE_FIELDS):
            self.assertTrue(accepts(self.schema, wire))
            document = materialize_observation(wire)
            validate_raw_observation(document)
            self.assertEqual({f: document[f] for f in WIRE_FIELDS}, wire)
            self.assertEqual(derive_event_class(document),
                             derive_event_class({'status': 'observed', **wire}))
            if document['status'] == 'abstain':
                self.assertEqual(document, ABSTENTION)
            accepted += 1
            statuses[document['status']] += 1
        self.assertEqual(accepted, 59049)
        self.assertEqual(statuses, {'observed': 59048, 'abstain': 1})

    def test_closed_shape_and_values(self):
        def rejected(document):
            self.assertFalse(accepts(self.schema, document))
            with self.assertRaises(ValueError):
                decode_wire_observation(json.dumps(document).encode())

        self.assertIs(self.schema['additionalProperties'], False)
        self.assertEqual(decode_wire_observation(json.dumps(ALL_WEAK).encode()), ALL_WEAK)
        rejected({**ALL_WEAK, 'extra': 'forbidden'})
        for status in ['observed', 'abstain']:
            rejected({**ALL_WEAK, 'status': status})
        for field in WIRE_FIELDS:
            rejected({f: v for f, v in ALL_WEAK.items() if f != field})
            for invalid in ['outside-enum', None, 1, 1.5, True, [], {}]:
                rejected({**ALL_WEAK, field: invalid})

    def test_strict_decode(self):
        text = json.dumps(ALL_WEAK)
        duplicate = text[:-1] + ', "activity_relation": "unclear"}'
        self.assertEqual(json.loads(duplicate), ALL_WEAK)
        cases = [(duplicate.encode(), 'duplicate key'),
                 (text.replace('"unclear"', 'NaN', 1).encode(), 'non-finite'),
                 (text.replace('"unclear"', '"\u00e9"', 1).encode('latin-1'), 'malformed'),
                 (b'', 'malformed'), (b'not json', 'malformed'),
                 (text.encode() + b' trailing', 'malformed'),
                 (b'[]', 'schema is invalid'), (b'null', 'schema is invalid'),
                 (text, 'exact bytes')]
        for raw, message in cases:
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, message):
                decode_wire_observation(raw)

    def test_v1_status_token_wipes_every_other_field(self):
        counts = completions(json.loads(COMPILED_V1.read_text()), FIELDS)
        self.assertEqual(FIELDS[0], 'status')
        self.assertEqual(counts['status', 'abstain'], 1)
        self.assertEqual(counts['status', 'observed'], 59049)

    def test_v2_no_single_value_restricts_the_others(self):
        counts = completions(self.schema, WIRE_FIELDS)
        self.assertEqual(len(counts), 30)
        self.assertEqual(set(counts.values()), {19683})
        self.assertEqual(restricting_values(self.schema, WIRE_FIELDS), {})

    def test_independence_check_catches_restored_abstain_branch(self):
        # Putting status and its abstain branch back into v2 rebuilds v1 exactly.
        observed, abstain = copy.deepcopy(self.schema), copy.deepcopy(self.schema)
        for branch in (observed, abstain):
            branch['required'].insert(0, 'status')
        observed['properties']['status'] = {'const': 'observed'}
        abstain['properties'] = {f: {'const': ABSTENTION[f]} for f in FIELDS}
        mutated = {'anyOf': [observed, abstain]}
        self.assertEqual(mutated, json.loads(COMPILED_V1.read_text()))
        self.assertEqual(restricting_values(mutated, FIELDS)['status', 'abstain'], 1)

        # The same defect hidden behind the first ten-field token is caught too.
        first = WIRE_FIELDS[0]
        observed, abstain = copy.deepcopy(self.schema), copy.deepcopy(self.schema)
        observed['properties'][first]['enum'].remove('unclear')
        abstain['properties'] = {f: {'const': v} for f, v in ALL_WEAK.items()}
        mutated = {'anyOf': [observed, abstain]}
        self.assertEqual(restricting_values(mutated, WIRE_FIELDS)[first, 'unclear'], 1)

    def test_prompt_and_schema_change_only_the_contract(self):
        v1 = json.loads((PROMPT_V1 / 'raw-observation-schema.json').read_text())
        v2 = json.loads((PROMPT_V2 / 'raw-observation-schema.json').read_text())
        for key in ('if', 'then'):
            del v1[key]
        del v1['properties']['status']
        v1['required'].remove('status')
        v1['title'] = 'aegis360.sparse-story-raw-observation.v2'
        self.assertEqual(v2, v1)

        old = (PROMPT_V1 / 'prompt.txt').read_text().split('\n\n')
        new = (PROMPT_V2 / 'prompt.txt').read_text().split('\n\n')
        self.assertEqual(new[0], old[0].replace('eleven fields', 'ten fields'))
        self.assertEqual(new[1], old[1].replace('status: observed | abstain\n', ''))
        self.assertEqual(new[2:-1], old[2:-1])
        self.assertEqual(len(new), len(old))
        self.assertNotIn('status', '\n'.join(new))
        self.assertNotIn('abstain', '\n'.join(new))

    def test_evidence_records_exact_raw_bytes_and_derived_status(self):
        wire = {**ALL_WEAK, 'activity_relation': 'same'}
        raw = json.dumps(wire, indent=2).encode()
        inputs = {'packet_id': 'packet-' + 'a' * 20, 'raw_output': raw,
                  **{name: 'b' * 64 for name in (
                      'private_packet_sha256', 'adapter_projection_sha256',
                      'model_asset_sha256', 'prompt_schema_bundle_sha256')}}
        evidence = bind_observation_v2(**inputs)
        self.assertEqual(evidence['schema_version'], 'aegis360.sparse-story-semantic-evidence.v2')
        self.assertEqual(evidence['wire_schema_version'], 'aegis360.sparse-story-raw-observation.v2')
        self.assertEqual(evidence['status_provenance'], 'derived_from_ten_wire_fields')
        self.assertEqual(evidence['derived_status'], 'observed')
        self.assertEqual(evidence['wire_observation'], wire)
        self.assertNotIn('raw_observation', evidence)
        self.assertEqual(evidence['inputs']['raw_output_sha256'], hashlib.sha256(raw).hexdigest())
        validate_bound_observation_v2(evidence, **inputs)
        with self.assertRaisesRegex(ValueError, 'exactly derive'):
            validate_bound_observation_v2(
                evidence, **{**inputs, 'raw_output': json.dumps(wire).encode()})
        with self.assertRaisesRegex(ValueError, 'packet ID'):
            bind_observation_v2(**{**inputs, 'packet_id': 'packet-x'})
        with self.assertRaisesRegex(ValueError, 'checksum'):
            bind_observation_v2(**{**inputs, 'model_asset_sha256': 'x'})

    def test_compiled_property_order(self):
        self.assertEqual(self.schema['required'], list(WIRE_FIELDS))
        self.assertEqual(list(self.schema['properties']), list(WIRE_FIELDS))
        self.assertEqual(WIRE_FIELDS, FIELDS[1:])


@unittest.skipUnless(sys.platform == 'darwin', 'grammar source needs Apple CryptoKit')
@unittest.skipUnless(shutil.which('swiftc'), 'swiftc is not installed')
class ObservationGrammarV2SwiftTests(unittest.TestCase):
    def test_swift_emits_checked_in_schema_and_rejects_others(self):
        tools = ROOT / 'tools/stage_a_vlm'
        schema = PROMPT_V2 / 'raw-observation-schema.json'
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            binary = work / 'emit'
            subprocess.run(['swiftc', '-module-cache-path', str(work / 'cache'),
                            str(tools / 'StageAObservationGrammarV2.swift'),
                            str(tools / 'StageAObservationGrammarV2EmitMain.swift'),
                            '-o', str(binary)], check=True, capture_output=True, timeout=300)

            def emit(path):
                return subprocess.run([str(binary), str(path)], capture_output=True, timeout=30)

            emitted = emit(schema)
            self.assertEqual(emitted.returncode, 0, emitted.stderr)
            self.assertEqual(emitted.stdout, COMPILED_V2.read_bytes())

            changed = work / 'changed.json'
            changed.write_bytes(schema.read_bytes() + b'\n')
            for wrong in (PROMPT_V1 / 'raw-observation-schema.json', changed):
                result = emit(wrong)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertIn(b'unsupportedSchema', result.stderr)


if __name__ == '__main__':
    unittest.main()

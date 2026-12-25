"""No-model checks for the 8B visible-state diagnostic v3 admission contract."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import inspect
import audit_stage_a_qwen8b_visible_state_diagnostic_v3 as audit


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.stage = Path(self.temp.name)
        self.freeze = self.stage / 'freeze.json'
        self.freeze.write_text('{}')
        self.vectors = audit.read(REPO / 'docs/experiments/stage-a-visible-state-freeze-v1.json')['author_vectors']
        self.controls = [{'case': c, 'expected': self.vectors[c]['expected_class'],
                          'expected_fields': self.vectors[c]['expected_fields']} for c in audit.ORDER]

    def raw(self, name):
        raw = dict(self.vectors[name]['expected_fields'])
        raw.setdefault('transition_support', 'supports')
        return raw

    def populate(self, schedule):
        for case, serial in schedule:
            out = self.stage / 'runs' / case / serial
            out.mkdir(parents=True)
            (out / 'result.json').write_text('{}')

    def test_full_field_miss_even_when_class_same(self):
        raw = self.raw('A'); raw['anonymous_participant_configuration'] = 'changed'
        observed = audit.compare(json.dumps(raw).encode(), self.controls[3])
        self.assertEqual(observed['observed'], 'abstain')
        self.assertFalse(observed['semantic_match'])
        self.assertIn('anonymous_participant_configuration', observed['field_mismatches'])
        self.assertEqual(len(observed['raw_observation']), 11)
        self.assertFalse(observed['full_field_diff']['anonymous_participant_configuration']['match'])
        self.assertEqual(observed['contract_compliance']['status'], 'semantic_miss')
        self.assertEqual(set(observed['full_field_diff']), set(self.controls[3]['expected_fields']))

    def test_all_frozen_vectors_and_b_c_ungated_transition_preserved(self):
        for case in self.controls:
            raw = self.raw(case['case'])
            result = audit.compare(json.dumps(raw).encode(), case)
            self.assertTrue(result['semantic_match'])
        for case in self.controls[:2]:
            raw = self.raw(case['case']); raw['transition_support'] = 'insufficient'
            self.assertTrue(audit.compare(json.dumps(raw).encode(), case)['semantic_match'])

    def test_invalid_raw_is_operational_failure(self):
        with self.assertRaises(ValueError):
            audit.compare(b'{}', self.controls[0])

    def test_semantic_miss_can_advance_only_after_replay(self):
        schedule = [('B', p) for p in audit.PROBES] + [('B', 'once')]
        self.populate(schedule)
        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)), patch.object(audit, 'audit_run', return_value={'semantic_match': False}) as replay:
            audit.admit('C', 'once', self.stage, self.freeze)
            self.assertEqual(replay.call_count, 6)

    def test_failed_operational_prerequisite_stops_next(self):
        self.populate([('B', p) for p in audit.PROBES] + [('B', 'once')])
        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)), patch.object(audit, 'audit_run', side_effect=ValueError('native operational failure')):
            with self.assertRaisesRegex(ValueError, 'native operational'):
                audit.admit('C', 'once', self.stage, self.freeze)

    def test_fifth_repeat_and_out_of_order_bypass(self):
        self.populate([('B', p) for p in audit.PROBES] + [(c, 'once') for c in audit.ORDER])
        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)):
            for case, serial in [('B', 'once'), ('A', 'once'), ('A', 'repeat'), ('E', 'once')]:
                with self.assertRaises(ValueError):
                    audit.admit(case, serial, self.stage, self.freeze)
        (self.stage / 'runs' / 'A' / 'repeat').mkdir()
        with self.assertRaisesRegex(ValueError, 'repeat/fifth'):
            audit.existing_runs(self.stage)

    def test_missing_probe_and_incomplete_run_stop(self):
        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)):
            with self.assertRaisesRegex(ValueError, 'missing prerequisite'):
                audit.admit('B', 'once', self.stage, self.freeze)
        self.populate([('B', 'probe')])
        (self.stage / 'runs/B/probe/result.json').write_text(json.dumps({'case': 'B', 'serial': 'probe', 'freeze_sha256': audit.sha(self.freeze), 'state': 'running'}))
        with self.assertRaisesRegex(ValueError, 'incomplete/failed'):
            audit.audit_run(self.stage / 'runs/B/probe', self.controls[0], 'probe', {}, audit.sha(self.freeze), self.stage)

    def input_fixture(self):
        # Real verify_inputs and image hash logic, with only the asset-tree observer replaced.
        repo = self.stage / 'repo'; repo.mkdir()
        vector_path = repo / 'docs/experiments/stage-a-visible-state-freeze-v1.json'
        vector_path.parent.mkdir(parents=True)
        vector_path.write_text(json.dumps({'author_vectors': self.vectors}))
        (repo / 'prompt.txt').write_text('frozen prompt')
        parity = self.stage / 'build/stage-a-pixel-parity-v2/audit.json'
        parity.parent.mkdir(parents=True); parity.write_text('{"state":"pass"}')
        (self.stage / 'prompt-manifest.json').write_text('{}')
        controls = copy.deepcopy(self.controls)
        for case in controls:
            root = self.stage / case['case']; (root / 'bundle').mkdir(parents=True); (root / 'raw').mkdir()
            rows = []
            for n in range(6):
                name = f'row-{n+1:02d}.png'; data = f'image-{n}'.encode()
                (root / 'bundle' / name).write_bytes(data); (root / 'raw' / name).write_bytes(data)
                rows.append({'media_ref': name})
            (root / 'private-input.json').write_text(json.dumps({'index': {'packets': [{'projection': {'rows': rows}}]}}))
            case['image_sha256s'] = [audit.sha(root / 'bundle' / row['media_ref']) for row in rows]
        (self.stage / 'manifest.json').write_text(json.dumps({'cases': controls}))
        priors = []
        for name in ('prior-v1.json', 'prior-v2.json'):
            path = self.stage / name
            path.write_text('{"case":"B","serial":"once","state":"invalid","monitor_stop_reason":"swap_limit","name":"%s"}\n' % name)
            priors.append({'path': str(path), 'sha256': audit.sha(path), 'case': 'B',
                           'serial': 'once', 'state': 'invalid', 'monitor_stop_reason': 'swap_limit'})
        frozen = dict(sequence=list(audit.ORDER), max_inference_calls=4, purpose='diagnostic_only', acceptance_authority=False,
                      retries=0, stops=dict(audit.STOPS),
                      prior_failed_attempts=priors,
                      host_at_freeze={'vm_swapusage': 'recorded', 'memory_pressure': 'recorded',
                                      'root_df_g': 'recorded', 'root_free_gib': 28},
                      source_sha256={'prompt.txt': audit.sha(repo / 'prompt.txt')}, evidence_sha256={}, original_file_stats={}, stage_sha256={})
        self.freeze.write_text(json.dumps(frozen)); (self.stage / 'freeze.sha256').write_text(audit.sha(self.freeze))
        return repo

    def verify_fixture(self, repo):
        with patch.object(audit, 'ROOT', self.stage), patch.object(audit, '_observe_asset_manifest_shape', return_value={}):
            return audit.verify_inputs(self.stage, self.freeze, repo)

    def test_stale_prompt_and_freeze(self):
        repo = self.input_fixture(); self.verify_fixture(repo)
        (repo / 'prompt.txt').write_text('stale')
        with self.assertRaisesRegex(ValueError, 'source changed'):
            self.verify_fixture(repo)
        self.freeze.write_text(self.freeze.read_text() + ' ')
        with self.assertRaisesRegex(ValueError, 'freeze seal'):
            self.verify_fixture(repo)

    def test_altered_image_and_reordered_rows(self):
        repo = self.input_fixture(); self.verify_fixture(repo)
        image = self.stage / 'C/bundle/row-01.png'; original = image.read_bytes(); image.write_bytes(b'altered')
        with self.assertRaisesRegex(ValueError, 'image order/hash'):
            self.verify_fixture(repo)
        image.write_bytes(original)
        path = self.stage / 'C/private-input.json'; gate = audit.read(path)
        gate['index']['packets'][0]['projection']['rows'].reverse(); path.write_text(json.dumps(gate))
        with self.assertRaisesRegex(ValueError, 'image order/hash'):
            self.verify_fixture(repo)

    def test_closed_bundle_rejects_extra_file(self):
        repo = self.input_fixture(); (self.stage / 'B/bundle/extra').write_text('extra')
        with self.assertRaisesRegex(ValueError, 'closed'):
            self.verify_fixture(repo)

    def test_published_index_stays_inside_the_closed_bundle(self):
        repo = self.input_fixture()
        (self.stage / 'B/bundle/adapter-index.json').write_text('{"closed":true}')
        self.verify_fixture(repo)
        (self.stage / 'B/bundle/note.txt').write_text('extra')
        with self.assertRaisesRegex(ValueError, 'closed'):
            self.verify_fixture(repo)

    def test_audit_schema_names_contract_diff_and_adr_counterexamples(self):
        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)):
            report = audit.audit(self.stage, self.freeze)
        self.assertEqual([row['case'] for row in report['contract_compliance']], list(audit.ORDER))
        self.assertTrue(all(row['status'] == 'not_executed' for row in report['contract_compliance']))
        for case in self.controls:
            fields = report['full_field_diff'][case['case']]['fields']
            self.assertEqual(set(fields), set(case['expected_fields']))
            self.assertTrue(all(item['observed'] is None and item['expected'] == case['expected_fields'][key]
                                 for key, item in fields.items()))
        section = report['decision_as_root_cause']
        self.assertEqual(section['adr'], 'ADR 0012')
        self.assertTrue(section['could_cause_undesired_results'])
        self.assertEqual(section['answer'], 'unresolved')
        self.assertFalse(section['demonstrated_on_these_four_cases'])
        self.assertEqual(section['counterexamples'], [
            'camera-mounted anchors',
            'tracked subjects during viewpoint change',
            'translation carrying event meaning',
        ])
        self.assertEqual(report['missing_coverage'], section['counterexamples'])
        self.assertNotIn('decision_as_root_cause', report['contract_compliance'][0])

    def test_semantic_miss_stays_in_the_audit_record(self):
        schedule = [('B', probe) for probe in audit.PROBES] + [('B', 'once')]
        self.populate(schedule)
        raw = self.raw('B')
        raw['foreground_rearrangement'] = 'present'
        observation = {
            'case': 'B', 'serial': 'once', 'state': 'observation_complete',
            'raw_observation': raw, 'observed': 'no_semantic_change',
            'expected': 'no_semantic_change', 'semantic_match': False,
            'field_mismatches': {'foreground_rearrangement': {'expected': 'absent', 'observed': 'present'}},
        }

        def fake_audit_run(out, case, serial, frozen, freeze_sha, stage=None):
            if serial == 'once':
                return observation
            return {'case': case['case'], 'serial': serial, 'state': 'probe_pass'}

        with patch.object(audit, 'verify_inputs', return_value=({}, self.controls)), \
                patch.object(audit, 'audit_run', side_effect=fake_audit_run):
            report = audit.audit(self.stage, self.freeze)
        self.assertEqual(report['audit'], 'pass')
        matched = next(row for row in report['contract_compliance'] if row['case'] == 'B')
        self.assertEqual(matched['status'], 'semantic_miss')
        self.assertFalse(matched['compliant'])
        self.assertFalse(report['full_field_diff']['B']['fields']['foreground_rearrangement']['match'])
        self.assertIsNone(report['full_field_diff']['C']['fields']['foreground_rearrangement']['observed'])
        self.assertEqual(next(row['status'] for row in report['contract_compliance'] if row['case'] == 'C'),
                         'not_executed')

    def test_retry_or_relaxed_stop_is_rejected(self):
        repo = self.input_fixture()
        self.verify_fixture(repo)
        frozen = audit.read(self.freeze)
        frozen['retries'] = 1
        self.freeze.write_text(json.dumps(frozen))
        (self.stage / 'freeze.sha256').write_text(audit.sha(self.freeze))
        with self.assertRaisesRegex(ValueError, 'retries'):
            self.verify_fixture(repo)
        frozen['retries'] = 0
        frozen['stops']['wall_seconds'] = 121
        self.freeze.write_text(json.dumps(frozen))
        (self.stage / 'freeze.sha256').write_text(audit.sha(self.freeze))
        with self.assertRaisesRegex(ValueError, 'resource stops'):
            self.verify_fixture(repo)

    def test_identity_is_the_8b_model_and_repaired_runtime_contract(self):
        self.assertEqual(audit.MODEL, Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen8b-model-runtime-v1'))
        self.assertEqual(audit.STAGE, Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen8b-visible-state-diagnostic-v3'))
        self.assertEqual(audit.FREEZE.name, 'stage-a-qwen8b-visible-state-diagnostic-freeze-v3.json')
        self.assertEqual(audit.MIN_ROOT_FREE_GIB, 10)
        self.assertEqual(tuple(path.name for path in audit.PRIOR_FAILED), ('result.json', 'result.json'))
        self.assertTrue(str(audit.PRIOR_FAILED[0]).endswith('stage-a-qwen8b-visible-state-diagnostic-v1/runs/B/once/result.json'))
        self.assertTrue(str(audit.PRIOR_FAILED[1]).endswith('stage-a-qwen8b-visible-state-diagnostic-v2/runs/B/once/result.json'))
        self.assertEqual(audit.STOPS['wall_seconds'], 120)
        self.assertEqual(audit.STOPS['sampled_rss_bytes'], 8 * 1024**3)
        self.assertEqual(audit.STOPS['host_swap_rise_bytes'], 8589934592)
        self.assertEqual(audit.STOPS['thermal'], ['serious', 'critical'])

    def test_runner_rejects_a_relaxed_wall_clock(self):
        import run_stage_a_qwen8b_visible_state_diagnostic_v3 as runner
        frozen = {'stops': dict(audit.STOPS), 'retries': 0}
        runner.enforce_limits(frozen)
        frozen['stops']['wall_seconds'] = 121
        with self.assertRaisesRegex(SystemExit, 'enforced limits'):
            runner.enforce_limits(frozen)
        frozen['stops']['wall_seconds'] = 120
        frozen['retries'] = 1
        with self.assertRaisesRegex(SystemExit, 'enforced limits'):
            runner.enforce_limits(frozen)

    def test_root_free_gate_uses_df_available(self):
        sample = 'Filesystem 1G-blocks Used Available Capacity Mounted on\n/dev/disk3s1s1 228 12 28 32% /\n'
        self.assertEqual(audit.parse_root_free_gib(sample), 28)
        audit.require_launch_room({'root_free_gib': 10, 'swap_bytes': 1, 'thermal': 'nominal'})
        with self.assertRaisesRegex(SystemExit, '10 GiB'):
            audit.require_launch_room({'root_free_gib': 9, 'swap_bytes': 1, 'thermal': 'nominal'})
        with self.assertRaisesRegex(SystemExit, 'host hot'):
            audit.require_launch_room({'root_free_gib': 28, 'swap_bytes': 1, 'thermal': 'serious'})

    def test_changed_prior_receipt_is_rejected(self):
        repo = self.input_fixture()
        self.verify_fixture(repo)
        prior = Path(audit.read(self.freeze)['prior_failed_attempts'][0]['path'])
        prior.write_text(prior.read_text() + 'x')
        with self.assertRaisesRegex(ValueError, 'prior failed'):
            self.verify_fixture(repo)

    def test_five_point_five_gib_does_not_stop_and_eight_point_six_does(self):
        import run_stage_a_qwen8b_visible_state_diagnostic_v3 as runner
        self.assertEqual(runner.MAX_SWAP_DELTA, 5 * 1024**3)
        self.assertEqual(runner.SWAP_RISE_LIMIT, 8589934592)
        frozen = {'stops': dict(audit.STOPS), 'retries': 0}
        runner.enforce_limits(frozen)
        frozen['stops']['host_swap_rise_bytes'] = 5 * 1024**3
        with self.assertRaisesRegex(SystemExit, 'enforced limits'):
            runner.enforce_limits(frozen)
        monitor = runner.DiagnosticMonitor(object(), 0, 8589934592)
        monitor.classify(5_500_000_000, 0, 'nominal')
        self.assertIsNone(monitor.stop_reason)
        monitor.classify(8_600_000_000, 0, 'nominal')
        self.assertEqual(monitor.stop_reason, 'swap_limit')
        with self.assertRaisesRegex(ValueError, '8589934592'):
            runner.DiagnosticMonitor(object(), 0, 5 * 1024**3)
        source = inspect.getsource(runner.DiagnosticMonitor._run)
        self.assertNotIn('MAX_SWAP_DELTA', source)
        self.assertIn('self.classify(', source)

    def test_changed_vector_is_not_relabelled(self):
        repo = self.input_fixture(); manifest = audit.read(self.stage / 'manifest.json')
        manifest['cases'][3]['expected_fields']['viewpoint_change'] = 'absent'
        (self.stage / 'manifest.json').write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'expected vector'):
            self.verify_fixture(repo)


if __name__ == '__main__':
    unittest.main()

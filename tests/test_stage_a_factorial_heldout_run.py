"""Prep checks for the held-out 4B run. No model load and no case call."""
import contextlib
import hashlib
import io
import json
import os
from fractions import Fraction
from pathlib import Path
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import audit_stage_a_factorial_heldout_run as audit
import prepare_stage_a_factorial_heldout_run as prepare

# Only an absent external data root skips. With the root mounted, missing or
# damaged frozen artifacts must still fail.
needs_data_root = unittest.skipUnless(
    os.path.isdir(audit.ROOT), f'external data root {audit.ROOT} is not mounted')


def mini_freeze(order=None):
    order = order or [f'c{index:02d}' for index in range(1, 41)]
    stops = {
        'host_swap_rise_bytes': 5368709120,
        'max_inference_calls': 40,
        'retries': 0,
        'root_free_minimum_bytes': 10 * 1024 ** 3,
        'sampled_rss_bytes': 8589934592,
        'thermal': ['serious', 'critical'],
        'wall_seconds': 120,
    }
    return {
        'acceptance_authority': False,
        'max_inference_calls': 40,
        'model_calls': 0,
        'purpose': 'diagnostic_only',
        'retries': 0,
        'run_order': {
            'order': [{'opaque_id': item, 'cell': 'F0B0', 'kind': 'main',
                       'in_h1_h3_decision': True, 'internal_id': item} for item in order],
            'seed': 1,
        },
        'stops': stops,
    }


def write_result(stage, case, serial, state):
    out = Path(stage) / 'runs' / case / serial
    out.mkdir(parents=True)
    (out / 'result.json').write_text(json.dumps({'case': case, 'serial': serial, 'state': state}))


def _manifest_row(case):
    return {
        'cell': case['cell'],
        'expected_class': case['expected_class'],
        'expected_fields': dict(case['expected_fields']),
        'in_h1_h3_decision': case['in_h1_h3_decision'],
        'internal_id': case['internal_id'],
        'kind': case['kind'],
        'opaque_id': case['opaque_id'],
    }


def _write_closed(stage, case, *, stdout_only=False):
    out = Path(stage) / 'runs' / case['opaque_id'] / 'once'
    out.mkdir(parents=True)
    stdout = json.dumps(case['expected_fields'], sort_keys=True).encode()
    request = b'{"synthetic":true}\n'
    stderr = b''
    (out / 'stdout.bin').write_bytes(stdout)
    (out / 'request.json').write_bytes(request)
    (out / 'stderr.bin').write_bytes(stderr)
    result = {
        'case': case['opaque_id'],
        'freeze_sha256': audit.SEAL,
        'invocations': 1,
        'monitor_stop_reason': None,
        'serial': 'once',
        'state': 'observation_complete',
        'stdout_sha256': hashlib.sha256(stdout).hexdigest(),
    }
    if not stdout_only:
        result['request_sha256'] = hashlib.sha256(request).hexdigest()
        result['stderr_sha256'] = hashlib.sha256(stderr).hexdigest()
    payload = json.dumps(result, indent=2, sort_keys=True) + '\n'
    (out / 'result.json').write_text(payload)
    if not stdout_only:
        (out / 'result.sha256').write_text(hashlib.sha256(payload.encode()).hexdigest() + '\n')


def _patch_result(stage, opaque_id, updates, keep_sidecar=True):
    path = Path(stage) / 'runs' / opaque_id / 'once' / 'result.json'
    result = json.loads(path.read_text())
    result.update(updates)
    payload = json.dumps(result, indent=2, sort_keys=True) + '\n'
    path.write_text(payload)
    sidecar = path.with_name('result.sha256')
    if keep_sidecar:
        sidecar.write_text(hashlib.sha256(payload.encode()).hexdigest() + '\n')
    elif sidecar.exists():
        sidecar.unlink()


def _pre_fix(stage):
    """Pre-fix rule: score the manifest and pass unless a row state is invalid."""
    manifest = json.loads((Path(stage) / 'manifest.json').read_text())
    observations = []
    for case in manifest['cases']:
        result_path = Path(stage) / 'runs' / case['opaque_id'] / 'once' / 'result.json'
        if not result_path.is_file():
            continue
        result = json.loads(result_path.read_text())
        if result.get('state') != 'observation_complete':
            observations.append({
                'opaque_id': case['opaque_id'],
                'cell': case['cell'],
                'kind': case['kind'],
                'in_h1_h3_decision': case['in_h1_h3_decision'],
                'state': result.get('state'),
            })
            continue
        observations.append(audit._load_observation(stage, case['opaque_id'], case))
    invalid = [row for row in observations if row.get('state') == 'invalid']
    complete = [row for row in observations
                if row.get('state') == 'observation_complete' and 'correct' in row]
    ready = (
        not invalid and len(complete) == 40
        and all(sum(1 for row in complete if row['kind'] == 'main' and row['cell'] == cell) == 8
                for cell in audit.CELLS))
    verdict = audit.verdict_from_rows(complete)['verdict'] if ready else None
    return {'audit': 'fail' if invalid else 'pass', 'verdict': verdict}


def _main_label(stage):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = audit.main(stage=stage)
    return code, buf.getvalue().splitlines()[0]


def fg_rows(cell, count, correct_count, expected):
    opposite = 'absent' if expected == 'present' else 'present'
    rows = []
    for index in range(count):
        observed = expected if index < correct_count else opposite
        rows.append({
            'cell': cell,
            'correct': observed == expected,
            'expected_fg': expected,
            'kind': 'main',
            'observed_fg': observed,
        })
    return rows


class HeldoutRunTests(unittest.TestCase):
    @needs_data_root
    def test_packet_matches_diagnostic_layout(self):
        frozen = audit.load_freeze()
        gate_bytes = audit.GATE.read_bytes()
        gate = json.loads(gate_bytes)
        early = (audit.SNAPSHOT / 'c01' / 'early.png').read_bytes()
        late = (audit.SNAPSHOT / 'c01' / 'late.png').read_bytes()
        self.assertEqual(audit.sha(audit.SNAPSHOT / 'c01' / 'early.png'),
                         frozen['blind_snapshot_png_sha256']['c01/early.png'])
        self.assertEqual(audit.sha(audit.SNAPSHOT / 'c01' / 'late.png'),
                         frozen['blind_snapshot_png_sha256']['c01/late.png'])
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / 'c01'
            built = prepare.build_packet(destination, early, late, gate, gate_bytes)
            self.assertEqual(built['raw_sha256s'], [audit.sha(audit.SNAPSHOT / 'c01' / 'early.png')] * 3
                             + [audit.sha(audit.SNAPSHOT / 'c01' / 'late.png')] * 3)
            index = json.loads((destination / 'bundle' / 'adapter-index.json').read_text())
            diagnostic = json.loads(audit.DIAGNOSTIC_INDEX.read_text())
            self.assertEqual(index, diagnostic)
            refs = prepare.packet_refs(gate)
            self.assertEqual(len(refs), 6)
            for ref in refs[:3]:
                self.assertEqual((destination / 'bundle' / ref).read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual((destination / 'raw' / 'row-01.png').read_bytes(), early)
            self.assertEqual((destination / 'raw' / 'row-02.png').read_bytes(), early)
            self.assertEqual((destination / 'raw' / 'row-03.png').read_bytes(), early)
            self.assertEqual((destination / 'raw' / 'row-04.png').read_bytes(), late)
            self.assertEqual((destination / 'raw' / 'row-05.png').read_bytes(), late)
            self.assertEqual((destination / 'raw' / 'row-06.png').read_bytes(), late)
            self.assertEqual(index['schema_version'], 'aegis360.sparse-story-adapter-index.v1')
            self.assertEqual(index['packets'][0]['projection']['packet_id'],
                             diagnostic['packets'][0]['projection']['packet_id'])

    def test_admit_rejects_repeat_out_of_order_and_41st(self):
        frozen = mini_freeze()
        order = audit.run_order_ids(frozen)
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            with self.assertRaisesRegex(ValueError, 'out-of-order'):
                audit.admit(order[0], 'once', stage, frozen)
            write_result(stage, order[0], 'probe', 'probe_pass')
            with self.assertRaisesRegex(ValueError, 'no repeats'):
                audit.admit(order[0], 'probe', stage, frozen)
            for case in order:
                write_result(stage, case, 'once', 'observation_complete')
            with self.assertRaisesRegex(ValueError, '41st call'):
                audit.admit('c41', 'once', stage, frozen)

    def test_limits_reject_wall_retries_and_swap(self):
        wall = mini_freeze()
        wall['stops']['wall_seconds'] = 121
        with self.assertRaisesRegex(ValueError, 'wall'):
            audit.enforce_limits(wall)
        retries = mini_freeze()
        retries['retries'] = 1
        with self.assertRaisesRegex(ValueError, 'retries'):
            audit.enforce_limits(retries)
        swap = mini_freeze()
        swap['stops']['host_swap_rise_bytes'] = 5368709121
        with self.assertRaisesRegex(ValueError, 'swap stop'):
            audit.enforce_limits(swap)
        audit.enforce_limits(mini_freeze())

    def test_fisher_exact_known_values(self):
        self.assertEqual(audit.fisher_one_sided(2, 2, 0, 2), Fraction(1, 6))
        self.assertEqual(audit.fisher_one_sided(4, 4, 0, 4), Fraction(1, 70))
        self.assertEqual(audit.fisher_one_sided(0, 2, 2, 2), Fraction(1, 1))
        self.assertEqual(audit.fisher_one_sided(3, 4, 1, 4), Fraction(17, 70))
        self.assertGreater(audit.fisher_one_sided(0, 2, 2, 2), Fraction(1, 20))

    def test_verdict_h1(self):
        rows = (fg_rows('F0B0', 8, 8, 'absent') + fg_rows('F1B0', 8, 8, 'present')
                + fg_rows('F0B1', 8, 0, 'absent') + fg_rows('F1B1', 8, 0, 'present'))
        verdict = audit.verdict_from_rows(rows)
        self.assertEqual(verdict['verdict'], 'H1')
        self.assertEqual(verdict['holds'], ['H1'])
        self.assertIsNone(verdict['precedence'])
        self.assertLess(verdict['fisher_p'], Fraction(1, 20))

    def test_verdict_h2(self):
        rows = (fg_rows('F0B0', 8, 8, 'absent') + fg_rows('F1B0', 8, 2, 'present')
                + fg_rows('F0B1', 8, 8, 'absent') + fg_rows('F1B1', 8, 1, 'present'))
        verdict = audit.verdict_from_rows(rows)
        self.assertEqual(verdict['verdict'], 'H2')
        self.assertEqual(verdict['holds'], ['H2'])
        self.assertLessEqual(verdict['h2_present_rate']['F1B0'], Fraction(1, 4))
        self.assertLessEqual(verdict['h2_present_rate']['F1B1'], Fraction(1, 4))

    def test_verdict_h3(self):
        rows = (fg_rows('F0B0', 8, 6, 'absent') + fg_rows('F1B0', 8, 6, 'present')
                + fg_rows('F0B1', 8, 6, 'absent') + fg_rows('F1B1', 8, 6, 'present'))
        rows.append({'cell': 'F0B0', 'kind': 'stratum_s', 'correct': False,
                     'expected_fg': 'absent', 'observed_fg': 'present'})
        verdict = audit.verdict_from_rows(rows)
        self.assertEqual(verdict['verdict'], 'H3')
        self.assertEqual(verdict['holds'], ['H3'])
        self.assertEqual(verdict['cell_rate']['F0B0'], Fraction(3, 4))

    def test_verdict_inconclusive(self):
        rows = (fg_rows('F0B0', 8, 4, 'absent') + fg_rows('F1B0', 8, 4, 'present')
                + fg_rows('F0B1', 8, 4, 'absent') + fg_rows('F1B1', 8, 4, 'present'))
        verdict = audit.verdict_from_rows(rows)
        self.assertEqual(verdict['verdict'], 'inconclusive')
        self.assertEqual(verdict['holds'], [])

    def test_verdict_precedence_and_insignificant_edge(self):
        overlap = (fg_rows('F0B0', 16, 16, 'absent') + fg_rows('F1B0', 8, 2, 'present')
                   + fg_rows('F0B1', 16, 0, 'absent') + fg_rows('F1B1', 8, 2, 'present'))
        both = audit.verdict_from_rows(overlap)
        self.assertEqual(both['holds'], ['H1', 'H2'])
        self.assertEqual(both['precedence'], 'H1')
        self.assertEqual(both['verdict'], 'H1')
        edge = (fg_rows('F0B0', 2, 2, 'absent') + fg_rows('F1B0', 2, 1, 'present')
                + fg_rows('F0B1', 2, 0, 'absent') + fg_rows('F1B1', 2, 1, 'present'))
        missed = audit.verdict_from_rows(edge)
        self.assertEqual(missed['p_same'], Fraction(3, 4))
        self.assertEqual(missed['p_repl'], Fraction(1, 4))
        self.assertEqual(missed['difference'], Fraction(1, 2))
        self.assertEqual(missed['fisher_p'], Fraction(17, 70))
        self.assertEqual(missed['verdict'], 'inconclusive')

    def test_semantic_miss_does_not_stop(self):
        frozen = mini_freeze()
        order = audit.run_order_ids(frozen)
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            for serial in audit.PROBES:
                write_result(stage, order[0], serial, 'probe_pass')
            write_result(stage, order[0], 'once', 'observation_complete')
            audit.admit(order[1], 'once', stage, frozen)
            calls = []

            fresh = Path(temp) / 'fresh'
            fresh.mkdir()

            def invoke(case, serial):
                calls.append((case, serial))
                if serial == 'once' and case == order[0]:
                    write_result(fresh, case, serial, 'observation_complete')
                    return 0
                if serial == 'once':
                    write_result(fresh, case, serial, 'invalid')
                    return 1
                write_result(fresh, case, serial, 'probe_pass')
                return 0
            outcome = audit.run_remaining(fresh, frozen, invoke)
            self.assertEqual(calls[5], (order[0], 'once'))
            self.assertEqual(calls[6], (order[1], 'once'))
            self.assertTrue(outcome['stopped'])
            self.assertEqual(outcome['reason'], 'operational failure')

    def test_operational_failure_stops(self):
        frozen = mini_freeze()
        order = audit.run_order_ids(frozen)
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            for serial in audit.PROBES:
                write_result(stage, order[0], serial, 'probe_pass')
            write_result(stage, order[0], 'once', 'invalid')
            with self.assertRaisesRegex(ValueError, 'operational failure'):
                audit.admit(order[1], 'once', stage, frozen)
            calls = []

            blocked = Path(temp) / 'blocked'
            blocked.mkdir()

            def invoke(case, serial):
                calls.append((case, serial))
                write_result(blocked, case, serial, 'invalid')
                return 1
            first = audit.run_remaining(blocked, frozen, invoke)
            second = audit.run_remaining(blocked, frozen, invoke)
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0], (order[0], 'probe'))
            self.assertEqual(first['reason'], 'operational failure')
            self.assertEqual(second['reason'], 'operational failure')
            self.assertEqual(second['launched'], [])

    def test_incomplete_and_invalid_refuse_verdict(self):
        frozen = audit.load_freeze()
        empty = audit.assemble(frozen, [])
        self.assertEqual(empty['state'], 'incomplete')
        self.assertEqual(empty['verdict'], 'incomplete')
        self.assertEqual(empty['audit'], 'fail')
        self.assertEqual(empty['missing_coverage'], [
            'camera-mounted anchors',
            'tracked subjects during viewpoint change',
            'translation carrying event meaning',
        ])
        first = frozen['run_order']['order'][0]
        invalid = audit.assemble(frozen, [{
            'opaque_id': first['opaque_id'],
            'cell': first['cell'],
            'kind': first['kind'],
            'in_h1_h3_decision': first['in_h1_h3_decision'],
            'state': 'invalid',
        }])
        self.assertEqual(invalid['state'], 'incomplete')
        self.assertEqual(invalid['verdict'], 'invalid')
        self.assertEqual(invalid['audit'], 'fail')
        self.assertEqual(invalid['invalid_calls'], [first['opaque_id']])

    def _stage(self, mode):
        frozen = audit.load_freeze()
        sealed = audit.cases_by_id(frozen)
        order = audit.run_order_ids(frozen)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        stage = Path(temp.name)
        rows = [_manifest_row(sealed[opaque_id]) for opaque_id in order]
        if mode == 'flip_expected':
            fields = rows[order.index('c32')]['expected_fields']
            current = fields['foreground_rearrangement']
            fields['foreground_rearrangement'] = 'present' if current != 'present' else 'absent'
        if mode == 'swap_cell':
            row = rows[order.index('c32')]
            row['cell'] = 'F0B0' if row['cell'] != 'F0B0' else 'F0B1'
        if mode == 'reverse_order':
            rows = list(reversed(rows))
        manifest = {
            'cases': rows,
            'freeze_sha256': audit.SEAL,
            'model_calls': 0,
            'probe_case': order[0],
        }
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
        if mode == 'running':
            out = stage / 'runs' / 'c32' / 'once'
            out.mkdir(parents=True)
            (out / 'result.json').write_text(json.dumps({
                'case': 'c32',
                'freeze_sha256': audit.SEAL,
                'invocations': 0,
                'serial': 'once',
                'state': 'running',
            }, indent=2, sort_keys=True) + '\n')
            return stage
        for opaque_id in order:
            _write_closed(stage, sealed[opaque_id], stdout_only=mode == 'stdout_only')
        if mode == 'tamper_stdout':
            _patch_result(stage, 'c32', {'stdout_sha256': '0' * 64})
        elif mode == 'monitor_stop':
            _patch_result(stage, 'c32', {'monitor_stop_reason': 'swap_limit'})
        elif mode == 'invocations_zero':
            _patch_result(stage, 'c32', {'invocations': 0})
        elif mode == 'wrong_serial':
            _patch_result(stage, 'c32', {'serial': 'probe'})
        elif mode == 'wrong_freeze':
            _patch_result(stage, 'c32', {'freeze_sha256': 'ab' * 32})
        elif mode == 'wrong_case':
            _patch_result(stage, 'c32', {'case': 'c01'})
        elif mode == 'extra_dir':
            extra = stage / 'runs' / 'c99' / 'once'
            extra.mkdir(parents=True)
            (extra / 'result.json').write_text('{}\n')
        return stage

    def test_manifest_truth_is_compared_to_the_freeze(self):
        flipped = self._stage('flip_expected')
        self.assertEqual(_pre_fix(flipped), {'audit': 'pass', 'verdict': 'H3'})
        after = audit.audit(stage=flipped)
        self.assertEqual(after['verdict'], 'invalid')
        self.assertEqual(after['audit'], 'fail')
        self.assertNotIsInstance(after['verdict'], dict)
        self.assertEqual(_main_label(flipped), (1, 'invalid'))
        swapped = self._stage('swap_cell')
        self.assertEqual(_pre_fix(swapped), {'audit': 'pass', 'verdict': None})
        self.assertEqual(audit.audit(stage=swapped)['verdict'], 'invalid')
        reversed_order = self._stage('reverse_order')
        self.assertEqual(_pre_fix(reversed_order)['verdict'], 'H3')
        self.assertEqual(audit.audit(stage=reversed_order)['verdict'], 'invalid')
        self.assertEqual(_main_label(reversed_order), (1, 'invalid'))

    def test_completion_record_requires_identity_invocation_and_hashes(self):
        tampered = self._stage('tamper_stdout')
        self.assertEqual(_pre_fix(tampered), {'audit': 'pass', 'verdict': 'H3'})
        self.assertEqual(audit.audit(stage=tampered)['verdict'], 'invalid')
        self.assertEqual(audit.audit(stage=tampered)['audit'], 'fail')
        self.assertEqual(_main_label(tampered), (1, 'invalid'))
        expected = {
            'monitor_stop': 'incomplete',
            'invocations_zero': 'incomplete',
            'wrong_serial': 'invalid',
            'wrong_freeze': 'invalid',
            'wrong_case': 'invalid',
        }
        for mode, verdict in expected.items():
            with self.subTest(mode=mode):
                stage = self._stage(mode)
                self.assertEqual(_pre_fix(stage), {'audit': 'pass', 'verdict': 'H3'})
                self.assertEqual(audit.audit(stage=stage)['verdict'], verdict)
                self.assertEqual(_main_label(stage), (1, verdict))

    def test_incomplete_run_exits_nonzero_without_a_hypothesis(self):
        running = self._stage('running')
        self.assertEqual(_pre_fix(running), {'audit': 'pass', 'verdict': None})
        report = audit.audit(stage=running)
        self.assertEqual(report['verdict'], 'incomplete')
        self.assertEqual(report['audit'], 'fail')
        self.assertEqual(report['state'], 'incomplete')
        self.assertNotIn(report['verdict'], ('H1', 'H2', 'H3', 'inconclusive'))
        self.assertEqual(_main_label(running), (1, 'incomplete'))
        extra = self._stage('extra_dir')
        self.assertEqual(_pre_fix(extra), {'audit': 'pass', 'verdict': 'H3'})
        self.assertEqual(audit.audit(stage=extra)['verdict'], 'invalid')
        self.assertEqual(_main_label(extra), (1, 'invalid'))

    def test_stdout_sha256_alone_passes(self):
        stage = self._stage('stdout_only')
        report = audit.audit(stage=stage)
        self.assertEqual(report['state'], 'complete')
        self.assertEqual(report['audit'], 'pass')
        self.assertEqual(report['verdict']['verdict'], 'H3')
        self.assertEqual(_main_label(stage), (0, 'complete'))
        self.assertEqual(len(report['per_case']), 40)
        for row in report['per_case']:
            digests = row['on_disk_sha256']
            self.assertEqual(set(digests), {
                'request.json', 'stdout.bin', 'stderr.bin', 'result.json'})
            once = stage / 'runs' / row['opaque_id'] / 'once'
            for name, digest in digests.items():
                self.assertEqual(digest, audit.sha(once / name))
            recorded = json.loads((once / 'result.json').read_text())
            self.assertEqual(recorded['stdout_sha256'], digests['stdout.bin'])
            self.assertNotIn('request_sha256', recorded)
            self.assertNotIn('stderr_sha256', recorded)
            self.assertFalse((once / 'result.sha256').exists())

    def test_stdout_bytes_changed_with_valid_json(self):
        stage = self._stage('stdout_only')
        stdout = stage / 'runs' / 'c32' / 'once' / 'stdout.bin'
        stdout.write_bytes(stdout.read_bytes().replace(b': ', b':', 1))
        self.assertEqual(_pre_fix(stage)['verdict'], 'H3')
        self.assertEqual(_main_label(stage), (1, 'invalid'))

    def test_nested_digest_cannot_replace_stdout_sha256(self):
        stage = self._stage('stdout_only')
        path = stage / 'runs' / 'c32' / 'once' / 'result.json'
        result = json.loads(path.read_text())
        result['artifact_sha256'] = {'stdout.bin': result.pop('stdout_sha256')}
        path.write_text(json.dumps(result))
        self.assertEqual(_main_label(stage), (1, 'incomplete'))

    def test_closed_run_may_print_the_hypothesis(self):
        stage = self._stage('closed')
        self.assertEqual(_pre_fix(stage), {'audit': 'pass', 'verdict': 'H3'})
        report = audit.audit(stage=stage)
        self.assertEqual(report['state'], 'complete')
        self.assertEqual(report['audit'], 'pass')
        self.assertEqual(report['verdict']['verdict'], 'H3')
        self.assertEqual(_main_label(stage), (0, 'complete'))

    def test_foreground_margin_direction(self):
        trace = {'choices': [{
            'field': 'foreground_rearrangement',
            'prefix_tail': '  "foreground_rearrangement": "',
            'candidates': [
                {'token_fragment': 'abs', 'masked_score': 22},
                {'token_fragment': 'present', 'masked_score': 21},
                {'token_fragment': 'unc', 'masked_score': 10},
            ],
        }]}
        margin = audit.foreground_margin(trace)
        self.assertEqual(margin['direction'], 'absent')
        self.assertEqual(margin['margin'], 1)
        raw = {'status': 'observed', 'foreground_rearrangement': 'unclear'}
        self.assertFalse(audit.foreground_judgement(raw, 'present')['correct'])
        abstain = {'status': 'abstain', 'foreground_rearrangement': 'unclear'}
        self.assertEqual(audit.foreground_judgement(abstain, 'absent')['reason'], 'abstain-all-unclear')

    def test_limits_constant_is_the_strict_swap_stop(self):
        self.assertEqual(audit.SWAP_STOP, 5368709120)
        frozen = audit.load_freeze()
        self.assertEqual(frozen['stops']['host_swap_rise_bytes'], 5368709120)
        self.assertEqual(frozen['run_order']['seed'], 997064017)
        self.assertEqual(len(frozen['run_order']['order']), 40)


if __name__ == '__main__':
    unittest.main()

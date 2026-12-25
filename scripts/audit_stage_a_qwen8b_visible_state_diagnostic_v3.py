#!/usr/bin/env python3
"""Replay the 8B diagnostic v3 provenance and full-field comparisons; never acceptance authority."""
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_semantics import _strict_raw, derive_event_class
from aegis360.stage_a_six_row_receipt import validate_receipt
from aegis360.stage_a_row_role_receipt import validate_role_receipt
from aegis360.sparse_story_asset_tree import _observe_asset_manifest_shape
from aegis360.sparse_story_runner_contract import canonical_asset_manifest_shape_bytes

ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-qwen8b-visible-state-diagnostic-v3'
FREEZE = REPO / 'docs/experiments/stage-a-qwen8b-visible-state-diagnostic-freeze-v3.json'
MODEL = ROOT / 'build/stage-a-qwen8b-model-runtime-v1'
PRIOR_FAILED = (
    ROOT / 'build/stage-a-qwen8b-visible-state-diagnostic-v1/runs/B/once/result.json',
    ROOT / 'build/stage-a-qwen8b-visible-state-diagnostic-v2/runs/B/once/result.json',
)
MIN_ROOT_FREE_GIB = 10
ORDER = ('B', 'C', 'D', 'A')
PROBES = ('probe', 'probe-read', 'probe-model', 'probe-network', 'probe-write')
COUNTEREXAMPLES = (
    'camera-mounted anchors',
    'tracked subjects during viewpoint change',
    'translation carrying event meaning',
)
STOPS = {
    'host_swap_rise_bytes': 8 * 1024**3,
    'sampled_rss_bytes': 8 * 1024**3,
    'thermal': ['serious', 'critical'],
    'wall_seconds': 120,
}


def parse_root_free_gib(df_text):
    lines = [line for line in df_text.splitlines() if line.strip()]
    if len(lines) < 2:
        raise ValueError('df output is incomplete')
    fields = lines[-1].split()
    for index, token in enumerate(fields):
        if token.endswith('%') and index:
            try:
                return int(fields[index - 1])
            except ValueError as error:
                raise ValueError('df available column is invalid') from error
    raise ValueError('df available column is missing')


def require_launch_room(snapshot):
    if type(snapshot.get('root_free_gib')) is not int or snapshot['root_free_gib'] < MIN_ROOT_FREE_GIB:
        raise SystemExit('root SSD free space below 10 GiB')
    if snapshot.get('swap_bytes') is None or snapshot.get('thermal') in ('serious', 'critical'):
        raise SystemExit('resource monitor unavailable or host hot')


def host_snapshot():
    import subprocess
    from run_stage_a_guided_real_smoke_v3 import swap_bytes, thermal_state
    swapusage = subprocess.check_output(['sysctl', 'vm.swapusage'], text=True).strip()
    pressure = subprocess.check_output(['memory_pressure'], text=True)
    df_text = subprocess.check_output(['df', '-g', '/'], text=True)
    return {'vm_swapusage': swapusage, 'memory_pressure': pressure, 'root_df_g': df_text,
            'root_free_gib': parse_root_free_gib(df_text), 'swap_bytes': swap_bytes(),
            'thermal': thermal_state()}


def top_rss(limit=15):
    import subprocess
    text = subprocess.check_output(['ps', '-axo', 'rss=,pid=,comm='], text=True)
    rows = []
    for line in text.splitlines():
        parts = line.split(None, 2)
        if len(parts) != 3:
            continue
        rows.append((int(parts[0]), int(parts[1]), parts[2]))
    rows.sort(reverse=True)
    return [{'rss_kib': rss, 'pid': pid, 'command': command} for rss, pid, command in rows[:limit]]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def field_diff(expected_fields, raw):
    diff = {}
    for key, expected in expected_fields.items():
        if raw is None:
            diff[key] = {'expected': expected, 'observed': None, 'match': None}
        else:
            observed = raw.get(key)
            diff[key] = {'expected': expected, 'observed': observed, 'match': observed == expected}
    return diff


def decision_as_root_cause(frozen):
    review = frozen.get('decision_review') if isinstance(frozen, dict) else None
    if not isinstance(review, dict):
        review = {}
    return {
        'adr': 'ADR 0012',
        'question': 'whether ADR 0012 itself could cause undesired results',
        'could_cause_undesired_results': True,
        'answer': 'unresolved',
        'demonstrated_on_these_four_cases': False,
        'counterexamples': list(COUNTEREXAMPLES),
        'recorded_open_counterexamples': review.get('open_counterexamples', list(COUNTEREXAMPLES)),
        'status': review.get('status', 'unvalidated_on_natural_footage'),
        'separate_from_contract_compliance': True,
        'missing_coverage': list(COUNTEREXAMPLES),
        'independent_evidence': (
            'Author-derived full-field expectations are not independent validation of ADR 0012. '
            'This diagnostic carries no natural labels.'
        ),
        'counterfactual_comparison': (
            'No retained model output is reinterpreted. Preparation does not invent a counterfactual class.'
        ),
        'reopen_recommendation': (
            'Retain ADR 0012 with these limitations. Do not supersede it from preparation '
            'or from agreement on these four drawings.'
        ),
    }


def verify_inputs(stage=STAGE, freeze=FREEZE, repo=REPO):
    f = read(freeze)
    require((stage / 'freeze.sha256').read_text().strip() == sha(freeze), 'freeze seal changed')
    require(f['sequence'] == list(ORDER) and f['max_inference_calls'] == 4
            and f['purpose'] == 'diagnostic_only' and f['acceptance_authority'] is False,
            'diagnostic schedule/authority changed')
    require(f.get('retries') == 0, 'retries are forbidden')
    require(f.get('stops') == STOPS, 'resource stops changed')
    priors = f.get('prior_failed_attempts')
    require(isinstance(priors, list) and len(priors) == 2
            and len({item.get('path') for item in priors}) == 2, 'prior failed attempts changed')
    for prior in priors:
        require(isinstance(prior, dict) and prior.get('case') == 'B' and prior.get('serial') == 'once'
                and prior.get('state') == 'invalid' and prior.get('monitor_stop_reason') == 'swap_limit'
                and sha(Path(prior['path'])) == prior.get('sha256'), 'prior failed attempt changed')
    host = f.get('host_at_freeze')
    require(isinstance(host, dict) and host.get('vm_swapusage') and host.get('memory_pressure')
            and host.get('root_df_g') and type(host.get('root_free_gib')) is int
            and host['root_free_gib'] >= MIN_ROOT_FREE_GIB, 'freeze host snapshot missing')
    for name, expected in f['source_sha256'].items():
        require(sha(repo / name) == expected, 'source changed: ' + name)
    for name, expected in f['original_file_stats'].items():
        p = Path(name)
        require({'size': p.stat().st_size, 'mtime_ns': p.stat().st_mtime_ns, 'sha256': sha(p)} == expected, 'original changed: ' + name)
    for name, expected in f['evidence_sha256'].items():
        require(sha(Path(name)) == expected, 'evidence changed: ' + name)
    require(read(ROOT / 'build/stage-a-pixel-parity-v2/audit.json')['state'] == 'pass',
            'pixel prerequisite failed')
    for name, expected in f['stage_sha256'].items():
        require(sha(stage / name) == expected, 'staged input changed: ' + name)
    prompt = _observe_asset_manifest_shape(root=stage / 'prompt_schema', asset_kind='prompt_schema')
    require(prompt == read(stage / 'prompt-manifest.json'), 'prompt manifest mismatch')
    controls = read(stage / 'manifest.json')['cases']
    require([r['case'] for r in controls] == list(ORDER), 'case order changed')
    vectors = read(repo / 'docs/experiments/stage-a-visible-state-freeze-v1.json')['author_vectors']
    for case in controls:
        name = case['case']; source = stage / name
        require(case['expected_fields'] == vectors[name]['expected_fields']
                and case['expected'] == vectors[name]['expected_class'], 'expected vector changed')
        gate = read(source / 'private-input.json')
        rows = gate['index']['packets'][0]['projection']['rows']
        refs = [r['media_ref'] for r in rows]
        require(len(refs) == 6 and len(set(refs)) == 6, 'six unique rows required')
        actual_files = {str(p.relative_to(source / 'bundle')) for p in (source / 'bundle').rglob('*') if p.is_file()}
        # The publisher's closed tree is the six media rows plus adapter-index.json.
        require(set(refs) <= actual_files <= set(refs) | {'adapter-index.json'}, 'bundle must be closed')
        require([sha(source / 'bundle' / ref) for ref in refs] == case['image_sha256s'], 'image order/hash mismatch')
        require([sha(source / 'raw' / f'row-{n+1:02d}.png') for n in range(6)] == case['image_sha256s'], 'raw image order/hash mismatch')
    return f, controls


def compare(raw_bytes, case):
    raw = _strict_raw(raw_bytes)
    observed = derive_event_class(raw)
    mismatches = {k: {'expected': v, 'observed': raw.get(k)}
                  for k, v in case['expected_fields'].items() if raw.get(k) != v}
    semantic_match = not mismatches and observed == case['expected']
    return dict(raw_observation=raw, observed=observed, expected=case['expected'],
                field_mismatches=mismatches, full_field_diff=field_diff(case['expected_fields'], raw),
                contract_compliance={'case': case['case'], 'compliant': semantic_match,
                                     'expected_class': case['expected'], 'observed_class': observed,
                                     'status': 'compliant' if semantic_match else 'semantic_miss'},
                semantic_match=semantic_match)


def audit_run(out, case, serial, frozen, freeze_sha, stage=STAGE):
    r = read(out / 'result.json')
    require(r['case'] == case['case'] and r['serial'] == serial, 'run identity')
    require(r['freeze_sha256'] == freeze_sha, 'run freeze identity')
    require(r['state'] == ('probe_pass' if serial in PROBES else 'observation_complete'), 'incomplete/failed run')
    require(r['invocations'] == 1 and r['returncode'] == 0 and r['completed']
            and r['group_gone'] and r['postcheck_passed'] and not r['transport_failure_flags']
            and r['monitor_stop_reason'] is None, 'native operational failure')
    require(r['peak_sampled_rss_bytes'] <= 8 * 1024**3
            and r['peak_swap_bytes'] - r['baseline_swap_bytes'] <= STOPS['host_swap_rise_bytes']
            and r['peak_thermal'] in ('nominal', 'fair'), 'resource limit')
    for name, expected in r['artifact_sha256'].items():
        require(sha(out / name) == expected, 'run artifact changed: ' + name)
    for required in ('request.json', 'backend-manifest.json', 'stdout.bin', 'stderr.bin'):
        require(required in r['artifact_sha256'], 'missing artifact provenance')
    request = read(out / 'request.json')
    gate = read(stage / case['case'] / 'private-input.json')
    projection = gate['index']['packets'][0]['projection']
    require(request['projection'] == projection, 'request projection mismatch')
    refs = [row['media_ref'] for row in projection['rows']]
    require(request['media'] == [{'media_ref': ref, 'path': ref} for ref in refs], 'request media mismatch')
    require(request['model'] == {'root_path': str(MODEL),
            'manifest_sha256': frozen['model_manifest_sha256']}, 'request model mismatch')
    require(request['prompt_schema'] == {'root_path': str(stage / 'prompt_schema'),
            'manifest_sha256': digest(canonical_asset_manifest_shape_bytes(read(stage / 'prompt-manifest.json'))),
            'prompt_path': 'prompt.txt', 'schema_path': 'raw-observation-schema.json'}, 'request prompt mismatch')
    if serial in PROBES:
        if serial == 'probe-write':
            require((out / 'scratch/probe-marker').read_bytes() == b'synthetic-scratch-write-v1', 'write probe marker')
        return {'case': case['case'], 'serial': serial, 'state': 'probe_pass'}
    require(r['peak_sampled_rss_bytes'] > 0, 'RSS sample missing')
    for required in ('scratch/input-receipt.json', 'scratch/row-role-receipt.json',
                     'scratch/stage-a-guided-metrics.json', 'scratch/memory-progress.jsonl'):
        require(required in r['artifact_sha256'], 'missing inference provenance')
    receipt = read(out / 'scratch/input-receipt.json')
    validate_receipt(receipt, case['image_sha256s'])
    validate_role_receipt(read(out / 'scratch/row-role-receipt.json'), receipt,
                          (stage / 'prompt_schema/prompt.txt').read_text())
    metrics = read(out / 'scratch/stage-a-guided-metrics.json')
    require(metrics == r['mlx_metrics'] and all(type(metrics.get(k)) is int and metrics[k] >= 0
            for k in ('peak_active_bytes', 'final_active_bytes', 'final_cache_bytes'))
            and metrics['peak_active_bytes'] >= metrics['final_active_bytes'], 'MLX metrics')
    samples = [json.loads(line) for line in (out / 'scratch/memory-progress.jsonl').read_text().splitlines()]
    require(samples and samples[0]['stage'] == 'before_load'
            and any(s['stage'] == 'after_generate' for s in samples)
            and all(s['cache_limit_bytes'] == frozen['cache_limit_bytes'] for s in samples), 'memory telemetry')
    comparison = compare((out / 'stdout.bin').read_bytes(), case)
    require(all(r[k] == v for k, v in comparison.items()), 'comparison replay mismatch')
    return dict(case=case['case'], serial=serial, state=r['state'], **comparison)


def existing_runs(stage=STAGE):
    runs = stage / 'runs'
    if not runs.exists():
        return set()
    paths = set()
    for case in runs.iterdir():
        require(case.is_dir() and case.name in ORDER, 'unexpected case/run')
        for serial in case.iterdir():
            require(serial.is_dir() and (serial.name == 'once' or (case.name == 'B' and serial.name in PROBES)), 'repeat/fifth run forbidden')
            paths.add((case.name, serial.name))
    return paths


def admit(case, serial, stage=STAGE, freeze=FREEZE):
    require(case in ORDER and (serial == 'once' or (case == 'B' and serial in PROBES)), 'invalid schedule entry')
    f, controls = verify_inputs(stage, freeze)
    present = existing_runs(stage)
    require((case, serial) not in present, 'no repeats/retries')
    schedule = [('B', p) for p in PROBES] + [(c, 'once') for c in ORDER]
    index = schedule.index((case, serial))
    require(present == set(schedule[:index]), 'missing prerequisite or out-of-order run')
    for name, previous in schedule[:index]:
        row = next(c for c in controls if c['case'] == name)
        audit_run(stage / 'runs' / name / previous, row, previous, f, sha(freeze), stage)
    return f, next(c for c in controls if c['case'] == case)


def audit(stage=STAGE, freeze=FREEZE):
    f, controls = verify_inputs(stage, freeze)
    present = existing_runs(stage)
    schedule = [('B', p) for p in PROBES] + [(c, 'once') for c in ORDER]
    rows = []; gap = False
    for case, serial in schedule:
        if (case, serial) not in present:
            gap = True
            continue
        require(not gap, 'execution after missing prerequisite')
        row = next(c for c in controls if c['case'] == case)
        rows.append(audit_run(stage / 'runs' / case / serial, row, serial, f, sha(freeze), stage))
    observations = [r for r in rows if r['serial'] == 'once']
    by_case = {r['case']: r for r in observations}
    compliance = []
    diffs = {}
    for case in controls:
        row = by_case.get(case['case'])
        raw = None if row is None else row.get('raw_observation')
        diff = field_diff(case['expected_fields'], raw)
        if row is None:
            status, compliant, observed_class = 'not_executed', None, None
        else:
            observed_class = row.get('observed')
            compliant = all(item['match'] for item in diff.values()) and observed_class == case['expected']
            status = 'compliant' if compliant else 'semantic_miss'
        compliance.append({'case': case['case'], 'status': status, 'compliant': compliant,
                           'expected_class': case['expected'], 'observed_class': observed_class})
        diffs[case['case']] = {'expected_class': case['expected'], 'observed_class': observed_class,
                                'fields': diff}
    decision = decision_as_root_cause(f)
    return {'audit': 'pass', 'purpose': 'diagnostic_only', 'acceptance_authority': False,
            'state': 'complete' if len(observations) == 4 else 'incomplete',
            'inference_calls': len(observations), 'unexecuted_inference_calls': 4 - len(observations),
            'probe_count': len(rows) - len(observations),
            'contract_compliance': compliance, 'full_field_diff': diffs,
            'decision_as_root_cause': decision,
            'independent_evidence': decision['independent_evidence'],
            'counterfactual_comparison': decision['counterfactual_comparison'],
            'missing_coverage': decision['missing_coverage'],
            'reopen_recommendation': decision['reopen_recommendation'],
            'rows': rows}


if __name__ == '__main__':
    try:
        print(json.dumps(audit(), sort_keys=True, indent=2))
    except (ValueError, KeyError, OSError) as error:
        print(json.dumps({'audit': 'fail', 'acceptance_authority': False, 'error': str(error)}))
        sys.exit(1)

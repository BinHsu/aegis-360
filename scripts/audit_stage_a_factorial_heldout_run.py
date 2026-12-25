#!/usr/bin/env python3
"""Audit the held-out 4B run.

H1, H2, H3, or inconclusive is printed only for a closed 40-call run.
Any other tree is verdict incomplete, or invalid when the recorded stdout
hash or the sealed case truth does not match, and the process exits non-zero.
The auditor hashes request.json, stdout.bin, stderr.bin, and result.json
from disk. Only stdout_sha256 must be recorded and match.
"""
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
import statistics
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from aegis360.sparse_story_semantics import FIELDS, _strict_raw, derive_event_class

ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT / 'build/stage-a-factorial-heldout-run-v1'
SNAPSHOT = ROOT / 'build/stage-a-factorial-heldout-v1/blind-snapshot'
GATE = ROOT / 'build/stage-a-qwen-occlusion-controls-v1/static/private-input.json'
FREEZE = REPO / 'docs/experiments/stage-a-factorial-heldout-freeze-v1.json'
SEAL = '979efe19477387366b5f8218e507c4f43e8f7995122187933edead9419992e5d'
DIAGNOSTIC_INDEX = (ROOT / 'build/stage-a-visible-state-local-diagnostic-v1'
                    / 'A/bundle/adapter-index.json')
SOURCE_FREEZE = REPO / 'docs/experiments/stage-a-visible-state-local-diagnostic-freeze-v1.json'
PROBES = ('probe', 'probe-read', 'probe-model', 'probe-network', 'probe-write')
CELLS = ('F0B0', 'F1B0', 'F0B1', 'F1B1')
SAME_CELLS = ('F0B0', 'F1B0')
REPL_CELLS = ('F0B1', 'F1B1')
F1_CELLS = ('F1B0', 'F1B1')
COUNTEREXAMPLES = (
    'camera-mounted anchors',
    'tracked subjects during viewpoint change',
    'translation carrying event meaning',
)
SWAP_STOP = 5368709120
RSS_STOP = 8589934592
WALL_SECONDS = 120
ROOT_FREE_MINIMUM = 10 * 1024 ** 3
MAX_CALLS = 40
GIB = 1024 ** 3


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def enforce_limits(frozen):
    """Reject a freeze whose fences are not the sealed held-out values."""
    stops = frozen['stops']
    if stops.get('wall_seconds') != WALL_SECONDS:
        raise ValueError('wall')
    retries = frozen.get('retries', stops.get('retries'))
    if retries != 0 or stops.get('retries') != 0:
        raise ValueError('retries')
    if stops.get('host_swap_rise_bytes') != SWAP_STOP:
        raise ValueError('swap stop')
    if stops.get('sampled_rss_bytes') != RSS_STOP:
        raise ValueError('rss stop')
    if stops.get('thermal') != ['serious', 'critical']:
        raise ValueError('thermal stop')
    if stops.get('root_free_minimum_bytes') != ROOT_FREE_MINIMUM:
        raise ValueError('root free stop')
    if frozen.get('max_inference_calls') != MAX_CALLS or stops.get('max_inference_calls') != MAX_CALLS:
        raise ValueError('max calls')
    if frozen.get('acceptance_authority') is True:
        raise ValueError('acceptance authority')


def load_freeze(path=FREEZE):
    raw = Path(path).read_bytes()
    seal = Path(path).with_suffix('.sha256').read_text().strip()
    require(hashlib.sha256(raw).hexdigest() == seal == SEAL, 'freeze seal')
    frozen = json.loads(raw)
    enforce_limits(frozen)
    require(frozen.get('purpose') == 'diagnostic_only', 'purpose')
    require(frozen.get('acceptance_authority') is False, 'acceptance authority')
    require(frozen.get('model_calls') == 0, 'freeze model calls')
    require(frozen['run_order']['seed'] == 997064017, 'run-order seed')
    return frozen


def run_order_ids(frozen):
    order = [item['opaque_id'] for item in frozen['run_order']['order']]
    require(len(order) == MAX_CALLS and len(set(order)) == MAX_CALLS, 'run order')
    return order


def schedule_of(frozen):
    order = run_order_ids(frozen)
    probe_case = order[0]
    return [(probe_case, serial) for serial in PROBES] + [(case, 'once') for case in order]


def cases_by_id(frozen):
    rows = {row['opaque_id']: row for row in frozen['cases']}
    require(set(rows) == set(run_order_ids(frozen)), 'case ids')
    return rows


def existing_runs(stage, frozen):
    runs = Path(stage) / 'runs'
    if not runs.exists():
        return set()
    ids = set(run_order_ids(frozen))
    probe_case = run_order_ids(frozen)[0]
    found = set()
    for case_dir in runs.iterdir():
        require(case_dir.is_dir() and case_dir.name in ids, 'unexpected case/run')
        for serial_dir in case_dir.iterdir():
            allowed = serial_dir.is_dir() and (
                serial_dir.name == 'once'
                or (case_dir.name == probe_case and serial_dir.name in PROBES))
            require(allowed, 'unexpected serial')
            found.add((case_dir.name, serial_dir.name))
    return found


def _result(stage, case, serial):
    path = Path(stage) / 'runs' / case / serial / 'result.json'
    require(path.is_file(), 'missing result')
    return read(path)


def admit(case, serial, stage, frozen):
    """Reject a repeat, an out-of-order launch, or a 41st inference call.

    A previous observation_complete result is a semantic outcome and does not
    stop the schedule. A previous invalid result does.
    """
    enforce_limits(frozen)
    order = run_order_ids(frozen)
    probe_case = order[0]
    schedule = schedule_of(frozen)
    present = existing_runs(stage, frozen)
    once_done = sum(1 for _case, name in present if name == 'once')
    if serial == 'once' and once_done >= frozen['max_inference_calls']:
        raise ValueError('41st call')
    known = (serial == 'once' and case in order) or (serial in PROBES and case == probe_case)
    require(known, 'invalid schedule entry')
    require((case, serial) not in present, 'no repeats/retries')
    index = schedule.index((case, serial))
    require(present == set(schedule[:index]), 'missing prerequisite or out-of-order run')
    for previous_case, previous_serial in schedule[:index]:
        state = _result(stage, previous_case, previous_serial).get('state')
        if state == 'invalid':
            raise ValueError('operational failure stops the schedule')
        expected = 'probe_pass' if previous_serial in PROBES else 'observation_complete'
        require(state == expected, 'incomplete prerequisite')
    return frozen


def run_remaining(stage, frozen, invoke):
    """Walk the schedule forward. A non-zero return or an invalid result stops it.

    Completed observation_complete calls, including semantic misses, are not repeated.
    """
    enforce_limits(frozen)
    launched = []
    for case, serial in schedule_of(frozen):
        present = existing_runs(stage, frozen)
        if (case, serial) in present:
            state = _result(stage, case, serial).get('state')
            if state == 'invalid':
                return {'stopped': True, 'reason': 'operational failure', 'launched': launched}
            expected = 'probe_pass' if serial in PROBES else 'observation_complete'
            if state != expected:
                return {'stopped': True, 'reason': 'incomplete call', 'launched': launched}
            continue
        try:
            admit(case, serial, stage, frozen)
        except ValueError as error:
            return {'stopped': True, 'reason': str(error), 'launched': launched}
        try:
            returncode = invoke(case, serial)
        except SystemExit as error:
            return {'stopped': True, 'reason': 'prelaunch refusal', 'detail': str(error),
                    'launched': launched}
        launched.append({'case': case, 'serial': serial, 'returncode': returncode})
        if returncode != 0:
            return {'stopped': True, 'reason': 'operational failure', 'launched': launched}
    return {'stopped': False, 'reason': None, 'launched': launched}


def fisher_one_sided(correct_same, n_same, correct_repl, n_repl):
    """One-sided Fisher exact p for a higher correct rate in the same pool.

    Hypergeometric tail P(X >= correct_same) given the observed margins.
    """
    counts = (correct_same, n_same, correct_repl, n_repl)
    require(all(type(value) is int and value >= 0 for value in counts), 'counts')
    require(correct_same <= n_same and correct_repl <= n_repl, 'count exceeds n')
    total = n_same + n_repl
    correct = correct_same + correct_repl
    require(total > 0 and 0 < n_same < total, 'empty table')
    denominator = math.comb(total, n_same)
    require(denominator > 0, 'empty table')
    tail = 0
    for observed in range(correct_same, min(correct, n_same) + 1):
        other = n_same - observed
        if other < 0 or other > total - correct:
            continue
        tail += math.comb(correct, observed) * math.comb(total - correct, other)
    return Fraction(tail, denominator)


def _pool(rows, cells):
    chosen = [row for row in rows if row['kind'] == 'main' and row['cell'] in cells]
    return chosen


def _correct(row):
    return bool(row['correct'])


def verdict_from_rows(rows):
    """Pre-registered H1/H2/H3 rule. Precedence is H1, then H2, then H3."""
    same = _pool(rows, SAME_CELLS)
    repl = _pool(rows, REPL_CELLS)
    require(same and repl, 'empty pool')
    same_hits = sum(1 for row in same if _correct(row))
    repl_hits = sum(1 for row in repl if _correct(row))
    p_same = Fraction(same_hits, len(same))
    p_repl = Fraction(repl_hits, len(repl))
    difference = p_same - p_repl
    p_value = fisher_one_sided(same_hits, len(same), repl_hits, len(repl))
    h1 = (p_same >= Fraction(3, 4) and p_repl <= Fraction(1, 4)
          and difference >= Fraction(1, 2) and p_value < Fraction(1, 20))
    h2_rates = {}
    h2 = True
    for cell in F1_CELLS:
        group = _pool(rows, (cell,))
        require(group, 'empty F1 cell')
        hits = sum(1 for row in group if row['expected_fg'] == 'present'
                   and row['observed_fg'] == 'present')
        rate = Fraction(hits, len(group))
        h2_rates[cell] = rate
        if rate > Fraction(1, 4):
            h2 = False
    cell_rates = {}
    h3 = True
    for cell in CELLS:
        group = _pool(rows, (cell,))
        require(group, 'empty cell')
        rate = Fraction(sum(1 for row in group if _correct(row)), len(group))
        cell_rates[cell] = rate
        if rate < Fraction(3, 4):
            h3 = False
    holds = [name for name, flag in (('H1', h1), ('H2', h2), ('H3', h3)) if flag]
    if not holds:
        verdict = 'inconclusive'
        precedence = None
    else:
        verdict = holds[0]
        precedence = holds[0] if len(holds) > 1 else None
    return {
        'verdict': verdict,
        'holds': holds,
        'precedence': precedence,
        'p_same': p_same,
        'p_repl': p_repl,
        'difference': difference,
        'fisher_p': p_value,
        'h2_present_rate': h2_rates,
        'cell_rate': cell_rates,
        'same_correct': same_hits,
        'same_n': len(same),
        'repl_correct': repl_hits,
        'repl_n': len(repl),
    }


def foreground_judgement(raw, expected):
    """present-vs-absent correctness. unclear and abstain-all-unclear are incorrect."""
    if not isinstance(raw, dict):
        return {'correct': False, 'observed': None, 'reason': 'missing'}
    if raw.get('status') == 'abstain':
        return {'correct': False, 'observed': raw.get('foreground_rearrangement'),
                'reason': 'abstain-all-unclear'}
    observed = raw.get('foreground_rearrangement')
    if observed == 'unclear' or observed not in ('present', 'absent'):
        return {'correct': False, 'observed': observed, 'reason': 'unclear'}
    return {'correct': observed == expected, 'observed': observed,
            'reason': 'match' if observed == expected else 'mismatch'}


def compare_stdout(raw_bytes, case):
    """Derive the class from stdout. A field miss stays a completed observation."""
    raw = _strict_raw(raw_bytes)
    observed = derive_event_class(raw)
    expected_fields = case['expected_fields']
    mismatches = {key: {'expected': expected_fields[key], 'observed': raw.get(key)}
                  for key in expected_fields if raw.get(key) != expected_fields[key]}
    judgement = foreground_judgement(raw, expected_fields['foreground_rearrangement'])
    return {
        'class_match': observed == case['expected_class'],
        'field_mismatches': mismatches,
        'foreground_correct': judgement['correct'],
        'observed_class': observed,
        'raw_observation': raw,
        'semantic_match': not mismatches and observed == case['expected_class'],
    }


def foreground_margin(trace):
    """Top-5 margin at the foreground value token. Report only; not a gate."""
    if not isinstance(trace, dict):
        return None
    choice = None
    for item in trace.get('choices', []):
        if item.get('field') != 'foreground_rearrangement':
            continue
        tail = item.get('prefix_tail', '')
        if tail.endswith('foreground_rearrangement": "'):
            choice = item
            break
    if choice is None:
        return None
    candidates = choice.get('candidates') or []
    if not candidates:
        return None
    top = candidates[0]
    second = candidates[1]['masked_score'] if len(candidates) > 1 else top['masked_score']
    fragment = top.get('token_fragment', '')
    if fragment.startswith('present') or fragment == 'p':
        direction = 'present'
    elif fragment.startswith('abs') or fragment == 'a':
        direction = 'absent'
    elif fragment.startswith('unc') or fragment == 'u':
        direction = 'unclear'
    else:
        direction = 'other'
    return {
        'direction': direction,
        'margin': top['masked_score'] - second,
        'top_fragment': fragment,
        'top5': [{'token_fragment': item.get('token_fragment'),
                  'masked_score': item.get('masked_score')}
                 for item in candidates[:5]],
    }


def decision_section():
    return {
        'adr': 'ADR 0012',
        'question': 'whether the contract predicts the desired result',
        'contract_compliance_separate_from_desired_result': True,
        'could_cause_undesired_results': True,
        'answer': 'unresolved',
        'independent_evidence': (
            'Frozen expectations come from the construction mapping plus blind '
            'agreement on foreground and setting. They are not an independent '
            'natural-footage validation of ADR 0012.'
        ),
        'counterfactual_comparison': (
            'No retained model output is reinterpreted under a different contract. '
            'This audit does not invent a counterfactual class.'
        ),
        'missing_coverage': list(COUNTEREXAMPLES),
        'counterexamples': list(COUNTEREXAMPLES),
        'reopen_recommendation': (
            'Retain ADR 0012. Do not supersede it from this diagnostic, including '
            'if H1, H2, or H3 appears to hold. The three counterexample classes '
            'remain untested.'
        ),
        'acceptance_authority': False,
    }


def _fraction_json(value):
    if isinstance(value, Fraction):
        return {'numerator': value.numerator, 'denominator': value.denominator,
                'decimal': float(value)}
    if isinstance(value, dict):
        return {key: _fraction_json(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_fraction_json(item) for item in value]
    return value


def _median(values):
    if not values:
        return None
    return statistics.median(values)


TRUTH_FIELDS = (
    'cell', 'expected_class', 'expected_fields', 'in_h1_h3_decision',
    'internal_id', 'kind', 'opaque_id',
)
DISK_HASH_FILES = ('request.json', 'stdout.bin', 'stderr.bin', 'result.json')


def on_disk_sha256(out):
    """Hash the four once artifacts. None when any file is missing."""
    found = {}
    for name in DISK_HASH_FILES:
        path = Path(out) / name
        if not path.is_file():
            return None
        found[name] = sha(path)
    return found


def case_closure(out, opaque_id):
    """Return ok, incomplete, or invalid for one once directory.

    The runner's finished once state is observation_complete. A hypothesis
    also requires invocations, freeze identity, the four artifact files, and
    a recorded stdout_sha256 equal to the on-disk stdout bytes.
    """
    out = Path(out)
    result_path = out / 'result.json'
    if not result_path.is_file():
        return 'incomplete'
    try:
        result = read(result_path)
    except (OSError, ValueError):
        return 'invalid'
    if not isinstance(result, dict):
        return 'invalid'
    if result.get('case') != opaque_id or result.get('serial') != 'once':
        return 'invalid'
    if result.get('freeze_sha256') != SEAL:
        return 'invalid'
    if result.get('state') != 'observation_complete':
        return 'incomplete'
    if type(result.get('invocations')) is not int or result.get('invocations') != 1:
        return 'incomplete'
    if 'monitor_stop_reason' not in result or result['monitor_stop_reason'] is not None:
        return 'incomplete'
    disk = on_disk_sha256(out)
    if disk is None:
        return 'incomplete'
    if 'stdout_sha256' not in result:
        return 'incomplete'
    if result['stdout_sha256'] != disk['stdout.bin']:
        return 'invalid'
    return 'ok'


def manifest_truth_fault(manifest, frozen):
    """Return a reason when the mutable manifest disagrees with the sealed freeze."""
    if not isinstance(manifest, dict) or manifest.get('freeze_sha256') != SEAL:
        return 'manifest freeze'
    cases = manifest.get('cases')
    if not isinstance(cases, list):
        return 'manifest cases'
    order = run_order_ids(frozen)
    observed = [row.get('opaque_id') if isinstance(row, dict) else None for row in cases]
    if observed != order:
        return 'run order'
    sealed = cases_by_id(frozen)
    for row in cases:
        expected = sealed[row['opaque_id']]
        for field in TRUTH_FIELDS:
            if row.get(field) != expected.get(field):
                return 'manifest truth'
    return None


def _stub(opaque_id, case, out):
    result_path = Path(out) / 'result.json'
    state = 'not_executed'
    if result_path.is_file():
        try:
            loaded = read(result_path)
        except (OSError, ValueError):
            loaded = None
        if isinstance(loaded, dict) and loaded.get('state'):
            state = loaded['state']
        elif result_path.is_file():
            state = 'invalid'
    return {
        'opaque_id': opaque_id,
        'cell': case['cell'],
        'kind': case['kind'],
        'in_h1_h3_decision': case['in_h1_h3_decision'],
        'state': state,
        'expected_class': case['expected_class'],
    }


def _fail_closed(frozen, verdict, observations=None, detail=None):
    report = assemble(frozen, observations or [])
    report['audit'] = 'fail'
    report['state'] = 'incomplete'
    report['verdict'] = verdict
    report['cell_table'] = {}
    report['resource_telemetry'] = _telemetry([])
    report['note'] = verdict
    if detail is not None:
        report['closure_detail'] = detail
    return report


def assemble(frozen, observations):
    """Build the audit report. A hypothesis exists only when all 40 calls are closed."""
    by_id = {row['opaque_id']: row for row in observations}
    cases = cases_by_id(frozen) if 'cases' in frozen else {}
    invalid = [row['opaque_id'] for row in observations if row.get('state') == 'invalid']
    complete_ids = [row['opaque_id'] for row in observations
                    if row.get('state') == 'observation_complete']
    per_case = []
    rows = []
    for item in frozen['run_order']['order']:
        opaque_id = item['opaque_id']
        case = cases.get(opaque_id, item)
        observed = by_id.get(opaque_id)
        if observed is None:
            per_case.append({'opaque_id': opaque_id, 'cell': item['cell'], 'kind': item['kind'],
                             'state': 'not_executed', 'in_h1_h3_decision': item['in_h1_h3_decision']})
            continue
        row = {'opaque_id': opaque_id, 'cell': item.get('cell', case.get('cell')),
               'kind': item.get('kind', case.get('kind')),
               'state': observed.get('state'),
               'in_h1_h3_decision': item.get('in_h1_h3_decision'),
               'foreground_correct': observed.get('foreground_correct'),
               'observed_class': observed.get('observed_class'),
               'expected_class': case.get('expected_class')}
        if observed.get('on_disk_sha256'):
            row['on_disk_sha256'] = observed['on_disk_sha256']
        per_case.append(row)
        if observed.get('state') == 'observation_complete' and 'correct' in observed:
            rows.append(observed)
    ready = (not invalid and len(complete_ids) == MAX_CALLS and len(rows) == MAX_CALLS
             and all(sum(1 for row in rows if row['kind'] == 'main' and row['cell'] == cell) == 8
                     for cell in CELLS))
    verdict = 'invalid' if invalid else 'incomplete'
    if ready:
        verdict = _fraction_json(verdict_from_rows(rows))
    decision = decision_section()
    state = 'complete' if ready else 'incomplete'
    return {
        'acceptance_authority': False,
        'audit': 'pass' if ready else 'fail',
        'complete_calls': len(complete_ids),
        'decision_as_root_cause': decision,
        'counterfactual_comparison': decision['counterfactual_comparison'],
        'independent_evidence': decision['independent_evidence'],
        'invalid_calls': invalid,
        'missing_coverage': decision['missing_coverage'],
        'model_calls': len(complete_ids),
        'per_case': per_case,
        'purpose': 'diagnostic_only',
        'reopen_recommendation': decision['reopen_recommendation'],
        'state': state,
        'verdict': verdict,
    }


def _swap_rise(result):
    if result.get('peak_swap_bytes') is None or result.get('baseline_swap_bytes') is None:
        return None
    return result['peak_swap_bytes'] - result['baseline_swap_bytes']


def _load_observation(stage, opaque_id, case):
    out = Path(stage) / 'runs' / opaque_id / 'once'
    result = read(out / 'result.json')
    record = {
        'opaque_id': opaque_id,
        'cell': case['cell'],
        'kind': case['kind'],
        'in_h1_h3_decision': case['in_h1_h3_decision'],
        'state': result.get('state'),
        'expected_class': case['expected_class'],
        'elapsed_seconds': result.get('elapsed_seconds'),
        'peak_sampled_rss_bytes': result.get('peak_sampled_rss_bytes'),
        'swap_rise_bytes': _swap_rise(result),
        'peak_thermal': result.get('peak_thermal'),
    }
    disk = on_disk_sha256(out)
    if disk is not None:
        record['on_disk_sha256'] = disk
    if result.get('state') != 'observation_complete':
        return record
    raw = _strict_raw((out / 'stdout.bin').read_bytes())
    observed_class = derive_event_class(raw)
    expected_fields = case['expected_fields']
    mismatches = {key: {'expected': expected_fields[key], 'observed': raw.get(key)}
                  for key in expected_fields if raw.get(key) != expected_fields[key]}
    judgement = foreground_judgement(raw, expected_fields['foreground_rearrangement'])
    trace_path = out / 'scratch' / 'choice-trace.json'
    margin = foreground_margin(read(trace_path)) if trace_path.is_file() else None
    record.update(
        correct=judgement['correct'],
        foreground_correct=judgement['correct'],
        foreground_reason=judgement['reason'],
        observed_fg=judgement['observed'],
        expected_fg=expected_fields['foreground_rearrangement'],
        observed_class=observed_class,
        class_match=observed_class == case['expected_class'],
        field_mismatches=mismatches,
        viewpoint_match=raw.get('viewpoint_change') == expected_fields['viewpoint_change'],
        transition_match=raw.get('transition_support') == expected_fields['transition_support'],
        margin=margin,
        raw_observation=raw,
    )
    return record


def _cell_table(rows):
    table = {}
    for cell in CELLS:
        main = [row for row in rows if row['kind'] == 'main' and row['cell'] == cell
                and row.get('state') == 'observation_complete']
        stratum = [row for row in rows if row['kind'] == 'stratum_s' and row['cell'] == cell
                   and row.get('state') == 'observation_complete']
        margins = [row['margin'] for row in main if row.get('margin')]
        directions = {}
        for item in margins:
            directions[item['direction']] = directions.get(item['direction'], 0) + 1
        table[cell] = {
            'main_n': len(main),
            'main_foreground_correct': sum(1 for row in main if row.get('foreground_correct')),
            'stratum_s_n': len(stratum),
            'stratum_s_foreground_correct': sum(1 for row in stratum if row.get('foreground_correct')),
            'class_match_main': None if not main else (
                sum(1 for row in main if row.get('class_match')) / len(main)),
            'viewpoint_match_main': None if not main else (
                sum(1 for row in main if row.get('viewpoint_match')) / len(main)),
            'transition_support_match_main': None if not main else (
                sum(1 for row in main if row.get('transition_match')) / len(main)),
            'foreground_margin_direction_counts': directions,
            'foreground_margin_median': _median([item['margin'] for item in margins]),
            'gating_secondary_fields': False,
        }
    return table


def _telemetry(rows):
    done = [row for row in rows if row.get('state') == 'observation_complete']

    def span(key):
        values = [row[key] for row in done if type(row.get(key)) in (int, float)]
        if not values:
            return {'min': None, 'median': None, 'max': None, 'n': 0}
        return {'min': min(values), 'median': _median(values), 'max': max(values), 'n': len(values)}

    return {
        'elapsed_seconds': span('elapsed_seconds'),
        'peak_sampled_rss_bytes': span('peak_sampled_rss_bytes'),
        'swap_rise_bytes': span('swap_rise_bytes'),
    }


def audit(stage=STAGE, freeze_path=FREEZE):
    frozen = load_freeze(freeze_path)
    stage = Path(stage)
    manifest_path = stage / 'manifest.json'
    if not manifest_path.is_file():
        return _fail_closed(frozen, 'incomplete')
    try:
        manifest = read(manifest_path)
    except (OSError, ValueError):
        return _fail_closed(frozen, 'invalid', detail='manifest unreadable')
    truth = manifest_truth_fault(manifest, frozen)
    if truth:
        return _fail_closed(frozen, 'invalid', detail=truth)
    try:
        existing_runs(stage, frozen)
    except ValueError as error:
        return _fail_closed(frozen, 'invalid', detail=str(error))
    sealed = cases_by_id(frozen)
    order = run_order_ids(frozen)
    faults = []
    stubs = []
    for opaque_id in order:
        out = stage / 'runs' / opaque_id / 'once'
        closure = case_closure(out, opaque_id)
        if closure != 'ok':
            faults.append({'opaque_id': opaque_id, 'closure': closure})
        stubs.append(_stub(opaque_id, sealed[opaque_id], out))
    if faults:
        worst = 'invalid' if any(item['closure'] == 'invalid' for item in faults) else 'incomplete'
        return _fail_closed(frozen, worst, stubs, detail=faults)
    observations = [_load_observation(stage, opaque_id, sealed[opaque_id]) for opaque_id in order]
    report = assemble(frozen, observations)
    if report['state'] != 'complete' or not isinstance(report.get('verdict'), dict):
        return _fail_closed(frozen, 'incomplete', stubs)
    report['cell_table'] = _cell_table(observations)
    report['resource_telemetry'] = _telemetry(observations)
    report['secondary_fields_gating'] = False
    report['probe_case'] = manifest.get('probe_case')
    report['note'] = 'complete'
    return report


def main(stage=None):
    target = STAGE if stage is None else stage
    try:
        report = audit(stage=target)
    except (ValueError, KeyError, OSError) as error:
        print(json.dumps({'audit': 'fail', 'acceptance_authority': False,
                          'state': 'incomplete', 'verdict': 'invalid', 'error': str(error)}))
        return 1
    closed = report.get('state') == 'complete' and isinstance(report.get('verdict'), dict)
    label = 'complete' if closed else report.get('verdict')
    if label not in ('complete', 'incomplete', 'invalid'):
        label = 'incomplete'
        report['verdict'] = 'incomplete'
        report['audit'] = 'fail'
        report['state'] = 'incomplete'
    print(label)
    print(json.dumps(_fraction_json(report), sort_keys=True, indent=2))
    return 0 if closed else 1


if __name__ == '__main__':
    sys.exit(main())

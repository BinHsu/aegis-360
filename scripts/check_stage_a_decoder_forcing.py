#!/usr/bin/env python3
"""Replay retained grammar choice traces. No model weights and no inference.

The repaired adapter samples with argmax under the compiled schema
(StageAQwenRepairedAdapterMain.swift:145-151, GuidedGenerationLoop.swift:578-580).
Each retained record is the top 5 finite masked logits at a sampled step
(GuidedGenerationLoop.swift:279-304). Fast-forward tokens are not in the trace.
"""
import hashlib
import json
import math
from pathlib import Path

DATA = Path('/Volumes/T7/aegis-360-items/build')
STAGES = {
    '4b': DATA / 'stage-a-visible-state-local-diagnostic-v1',
    '8b': DATA / 'stage-a-qwen8b-visible-state-diagnostic-v3',
}
RESULT = Path('/private/tmp/claude-501/s/440408825051/scratchpad/1103-decoder-forcing-result.json')
CASES = ('B', 'C', 'D', 'A')
DISPUTED = (
    'foreground_rearrangement', 'viewpoint_change',
    'setting_relation', 'transition_support',
)
EQUAL = 1e-6

CITATIONS = {
    'compile_branches': 'tools/stage_a_vlm/StageAObservationGrammar.swift:19-37',
    'adapter_constraint': 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift:145-151',
    'adapter_trace_contents': 'tools/stage_a_vlm/StageAQwenRepairedAdapterMain.swift:165-166',
    'record_top5': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXGuidedGeneration/GuidedGenerationLoop.swift:279-304',
    'argmax': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXGuidedGeneration/GuidedGenerationLoop.swift:535-580',
    'fast_forward_ignores_sample': '/Volumes/T7/aegis-360-items/build/stage-a-qwen-pillow-packages-v1/mlx-swift-lm/Libraries/MLXGuidedGeneration/GuidedGenerationLoop.swift:320-325',
    'schema_if_then': 'prompt raw-observation-schema.json:20-32',
}


def load_schema(stage):
    schema = json.loads((stage / 'prompt_schema/raw-observation-schema.json').read_text())
    values = {name: tuple(spec['enum']) for name, spec in schema['properties'].items()}
    forced = {name: spec['const'] for name, spec in schema['then']['properties'].items()}
    return values, forced


def unique_value(fragment, values):
    text = fragment.strip()
    if not text or any(character.isspace() for character in fragment):
        return None
    hits = [value for value in values if value.startswith(text)]
    if len(hits) == 1:
        return hits[0]
    return None


def softmax(scores):
    peak = max(scores)
    weights = [math.exp(score - peak) for score in scores]
    total = sum(weights)
    return [weight / total for weight in weights]


def analyze_candidates(candidates, values):
    """Classify one retained top-k step. candidates are highest masked score first."""
    if not candidates:
        raise ValueError('choice record has no candidates')
    scores = [item['masked_score'] for item in candidates]
    if scores[0] != max(scores):
        raise ValueError('retained candidates are not masked-score order')
    mapped = [unique_value(item['token_fragment'], values) for item in candidates]
    distinct = []
    for value in mapped:
        if value is not None and value not in distinct:
            distinct.append(value)
    winner_tied = sum(score == scores[0] for score in scores) > 1
    chosen = mapped[0]
    other_scores = []
    best_by_value = {}
    for item, value in zip(candidates, mapped):
        if value is None:
            continue
        best_by_value[value] = max(best_by_value.get(value, item['masked_score']), item['masked_score'])
        if value != chosen:
            other_scores.append(item['masked_score'])
    if len(candidates) == 1:
        kind = 'forced_mask'
    elif len(distinct) >= 2:
        kind = 'free_choice'
    elif len(candidates) < 5 and len(distinct) == 1:
        kind = 'forced_mask'
    elif len(distinct) == 1:
        kind = 'single_enum_in_capped_top5'
    else:
        kind = 'no_enum_token'
    margin = None
    if chosen is not None and other_scores:
        margin = best_by_value[chosen] - max(other_scores)
    probabilities = softmax(scores)
    return {
        'kind': kind,
        'real_choice': kind == 'free_choice',
        'forced_mask': kind == 'forced_mask',
        'chosen_token_id': candidates[0]['token_id'],
        'chosen_fragment': candidates[0]['token_fragment'],
        'chosen_value': chosen,
        'winner_tied': winner_tied,
        'margin_to_next_candidate': scores[0] - scores[1] if len(scores) > 1 else None,
        'margin_to_other_enum': margin,
        'enums_in_top': distinct,
        'enums_absent_from_top': [value for value in values if value not in distinct],
        'top_is_complete_allowed_set': len(candidates) < 5,
        'bias_checked_raw_equals_masked': all(
            item['raw_score'] == item['masked_score'] for item in candidates),
        'candidates': [
            {
                'token_id': item['token_id'],
                'token_fragment': item['token_fragment'],
                'raw_score': item['raw_score'],
                'masked_score': item['masked_score'],
                'enum_value': value,
                'top5_softmax': probability,
            }
            for item, value, probability in zip(candidates, mapped, probabilities)
        ],
    }


def value_record(records, field, values):
    needle = '"' + field + '": "'
    hits = [record for record in records if record['prefix_tail'].endswith(needle)]
    enum_hits = [
        record for record in hits
        if any(unique_value(item['token_fragment'], values) for item in record['candidates'])
    ]
    if len(enum_hits) > 1:
        raise ValueError('more than one value sample for ' + field)
    return enum_hits[0] if enum_hits else None


def compare_samples(left, right):
    if left is None and right is None:
        return {'relation': 'both_unsampled'}
    if left is None or right is None:
        return {'relation': 'one_side_unsampled'}
    left_ids = [item['token_id'] for item in left['candidates']]
    right_ids = [item['token_id'] for item in right['candidates']]
    right_by_id = {item['token_id']: item['masked_score'] for item in right['candidates']}
    deltas = [
        abs(item['masked_score'] - right_by_id[item['token_id']])
        for item in left['candidates'] if item['token_id'] in right_by_id
    ]
    max_abs = max(deltas) if deltas else None
    same_argmax = left['candidates'][0]['token_id'] == right['candidates'][0]['token_id']
    same_order = left_ids == right_ids and max_abs is not None and max_abs <= EQUAL
    if same_order:
        relation = 'distributions_equal'
    elif same_argmax:
        relation = 'argmax_coincides_scores_differ'
    else:
        relation = 'argmax_differs'
    return {
        'relation': relation,
        'same_argmax_token': same_argmax,
        'same_chosen_value': left['chosen_value'] == right['chosen_value'],
        'max_abs_shared_token_delta': max_abs,
        'left_chosen_value': left['chosen_value'],
        'right_chosen_value': right['chosen_value'],
        'left_margin_to_other_enum': left['margin_to_other_enum'],
        'right_margin_to_other_enum': right['margin_to_other_enum'],
    }


def field_report(records, field, values, stdout_value, abstain_const, status_value):
    sample = value_record(records, field, values)
    if sample is None:
        forced = (
            status_value == 'abstain' and stdout_value == abstain_const
        )
        return {
            'value_sampled': False,
            'stdout_value': stdout_value,
            'abstain_const': abstain_const,
            'grammar_forced_const': forced,
            'real_choice': False,
            'forced_mask': forced,
            'kind': 'fast_forward_const' if forced else 'value_sample_missing',
        }
    analyzed = analyze_candidates(sample['candidates'], values)
    analyzed.update({
        'value_sampled': True,
        'token_index': sample['token_index'],
        'bias_zone': sample['bias_zone'],
        'stdout_value': stdout_value,
        'chosen_matches_stdout': analyzed['chosen_value'] is None or stdout_value.startswith(
            analyzed['chosen_value']) or analyzed['chosen_value'].startswith(stdout_value),
        'grammar_forced_const': False,
    })
    if analyzed['chosen_value'] != stdout_value:
        analyzed['chosen_matches_stdout'] = False
    return analyzed


def round_numbers(value):
    if isinstance(value, float):
        return round(value, 8)
    if isinstance(value, list):
        return [round_numbers(item) for item in value]
    if isinstance(value, dict):
        return {key: round_numbers(item) for key, item in value.items()}
    return value


def load_case(stage, case, values, forced):
    run = stage / 'runs' / case / 'once'
    trace = json.loads((run / 'scratch/choice-trace.json').read_text())
    stdout = json.loads((run / 'stdout.bin').read_text())
    metrics = json.loads((run / 'scratch/stage-a-guided-metrics.json').read_text())
    records = trace['choices']
    status = field_report(records, 'status', values['status'], stdout['status'], None, None)
    fields = {'status': status}
    for name in DISPUTED:
        fields[name] = field_report(
            records, name, values[name], stdout[name], forced[name], stdout['status'])
    zones = sorted({record['bias_zone'] for record in records})
    return {
        'stdout_sha256': hashlib.sha256((run / 'stdout.bin').read_bytes()).hexdigest(),
        'stdout': stdout,
        'choice_records': len(records),
        'bias_zones': zones,
        'metrics_keys': sorted(metrics),
        'fields': fields,
    }


def inventory(stage):
    present = {}
    for case in CASES:
        run = stage / 'runs' / case / 'once'
        files = sorted(path.relative_to(run).as_posix() for path in run.rglob('*') if path.is_file())
        present[case] = files
    return {
        'files_per_case': present,
        'choice_trace_holds': 'top-5 finite masked and raw logits, token id, fragment, field label, bias zone, prefix tail',
        'choice_trace_does_not_hold': 'full-vocabulary logits, probabilities, the fast-forward token ids, temperature',
        'metrics_hold': 'peak and final MLX memory only',
    }


def measure():
    reports = {}
    schema_pair = None
    for label, stage in STAGES.items():
        values, forced = load_schema(stage)
        if schema_pair is None:
            schema_pair = (values, forced)
        elif (values, forced) != schema_pair:
            raise ValueError('4B and 8B schemas differ')
        reports[label] = {
            'inventory': inventory(stage),
            'cases': {case: load_case(stage, case, values, forced) for case in CASES},
        }
    comparisons = {}
    for label in STAGES:
        cases = reports[label]['cases']
        for pair, left, right in (('D_vs_A', 'D', 'A'), ('B_vs_C', 'B', 'C')):
            comparisons[label + '_' + pair] = {
                name: compare_samples(
                    cases[left]['fields'][name] if cases[left]['fields'][name].get('value_sampled') else None,
                    cases[right]['fields'][name] if cases[right]['fields'][name].get('value_sampled') else None,
                )
                for name in ('status',) + DISPUTED
            }
    cross = {}
    for other in ('A', 'D'):
        cross['4b_A_vs_8b_' + other] = {
            name: compare_samples(
                reports['4b']['cases']['A']['fields'][name] if reports['4b']['cases']['A']['fields'][name].get('value_sampled') else None,
                reports['8b']['cases'][other]['fields'][name] if reports['8b']['cases'][other]['fields'][name].get('value_sampled') else None,
            )
            for name in ('status',) + DISPUTED
        }
    return {
        'schema': 'aegis360.stage-a-decoder-forcing-check.v1',
        'model_calls': 0,
        'weights_loaded': False,
        'citations': CITATIONS,
        'decoding': {
            'mode': 'greedy_argmax',
            'temperature': None,
            'bias_zone_expected': 'none',
            'retained_candidates': 5,
            'per_field_record_cap': 8,
            'identical_tensors_are_deterministic': True,
            'input_difference_reaches_output_only_through_sampled_logits': True,
        },
        'runs': reports,
        'comparisons': comparisons,
        'cross_model': cross,
    }


def main():
    document = round_numbers(measure())
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(document, indent=2, sort_keys=True) + '\n')
    brief = {}
    for label, pair in (('8b', 'D_vs_A'), ('8b', 'B_vs_C'), ('4b', 'D_vs_A'), ('4b', 'B_vs_C')):
        brief[label + '_' + pair] = {
            name: document['comparisons'][label + '_' + pair][name]['relation']
            for name in ('status',) + DISPUTED
        }
    print(json.dumps({'wrote': str(RESULT), 'relations': brief}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

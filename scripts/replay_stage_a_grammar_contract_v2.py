#!/usr/bin/env python3
"""Offline native token replay of the v2 observation grammar. No model weights.

Steps, each run once: build, run, audit.
"""
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
sys.path.insert(0, str(REPO / 'scripts'))
from aegis360.sparse_story_semantics import ABSTENTION, FIELDS, VALUES, validate_raw_observation
from aegis360.stage_a_observation_v2 import WIRE_FIELDS, decode_wire_observation
from build_stage_a_grammar_replay_v3 import EXPECTED_METALLIB, METALLIB, ROOT, XCODE, sha

NAME = 'stage-a-grammar-contract-v2-replay'
STAGE = ROOT / 'build' / (NAME + '-v1')
MODEL = ROOT / 'build/stage-a-qwen8b-model-runtime-v1'
TOKENIZER_FILES = ('tokenizer.json', 'tokenizer_config.json', 'config.json')
SOURCES = ('TokenizerBridge.swift', 'StageAObservationGrammar.swift',
           'StageAObservationGrammarV2.swift', 'StageAGrammarReplayV2ContractMain.swift')
SCHEMAS = {version: REPO / f'prompts/stage-a-visible-state-{version}/raw-observation-schema.json'
           for version in ('v1', 'v2')}
EVIDENCE = REPO / 'docs/experiments' / (NAME + '-evidence.json')
# Only the new stage is writable, so every retained directory stays read-only.
# The one exception is where macOS stages SwiftPM's atomic file replacements.
SANDBOX = ['/usr/bin/sandbox-exec', '-p',
           '(version 1)(allow default)(deny network*)(deny file-write*)'
           f'(allow file-write* (subpath "{STAGE}") (subpath "/dev")'
           r' (regex #"^/Volumes/T7/\.TemporaryItems/folders\.[0-9]+/TemporaryItems/NSIRD_swift"))']
WEAK = {field: ABSTENTION[field] for field in WIRE_FIELDS}
SCOPE = ('Model-free token-level grammar replay with the Qwen tokenizer only; '
         'no semantic accuracy or Stage A passage.')


def prepare_plan():
    """Cases with intended verdicts (None: only report what the engine does)."""
    cases, probes = [], []

    def add(name, contract, document, expected, text=None):
        text = json.dumps(document, indent=2) if text is None else text
        try:
            if contract == 'v2':
                decode_wire_observation(text.encode())
            else:
                validate_raw_observation(json.loads(text))
            binder = True
        except ValueError:
            binder = False
        cases.append({'name': name, 'contract': contract, 'text': text,
                      'expected': expected, 'binder_accepts': binder})

    strong = {field: next(v for v in ('observed', 'changed', 'supports', 'absent')
                          if v in VALUES[field]) for field in WIRE_FIELDS}
    add('all_weak', 'v2', WEAK, True)
    add('all_weak_compact', 'v2', WEAK, True, json.dumps(WEAK, separators=(',', ':')))
    add('all_weak_single_line', 'v2', WEAK, True, json.dumps(WEAK))
    add('all_observed_style', 'v2', strong, True)
    for index, field in enumerate(WIRE_FIELDS):
        for shift, value in enumerate(sorted(VALUES[field])):
            others = {f: sorted(VALUES[f])[(i + index + shift) % 3]
                      for i, f in enumerate(WIRE_FIELDS)}
            add(f'pair_{field}_{value}', 'v2', {**others, field: value}, True)
    first, second = WIRE_FIELDS[:2]
    for value in sorted(VALUES[second]):
        add(f'after_weak_first_{value}', 'v2', {**WEAK, second: value}, True)
        add(f'after_abstain_{value}', 'v1', {**ABSTENTION, first: value}, value == WEAK[first])
        add(f'after_observed_{value}', 'v1',
            {**ABSTENTION, 'status': 'observed', first: value}, True)
    add('status_observed_first', 'v2', {'status': 'observed', **strong}, False)
    add('v1_canonical_abstention', 'v2', ABSTENTION, False)
    for field in WIRE_FIELDS:
        add('missing_' + field, 'v2', {f: v for f, v in strong.items() if f != field}, False)
        add('outside_enum_' + field, 'v2', {**strong, field: 'maybe'}, False)
    add('extra_field_last', 'v2', {**strong, 'extra': 'forbidden'}, False)
    add('extra_field_first', 'v2', {'extra': 'forbidden', **strong}, False)
    add('null_value', 'v2', {**strong, first: None}, False)
    text = json.dumps(strong, indent=2)
    add('trailing_text', 'v2', strong, False, text + ' done')
    add('trailing_object', 'v2', strong, False, text + text)
    add('truncated', 'v2', strong, False, text[:-2])
    add('code_fence', 'v2', strong, False, '```json\n' + text + '\n```')
    add('trailing_newline', 'v2', strong, None, text + '\n')
    add('reordered_first_two', 'v2',
        {f: strong[f] for f in (second, first) + WIRE_FIELDS[2:]}, None)
    add('reordered_last_two', 'v2',
        {f: strong[f] for f in WIRE_FIELDS[:-2] + (WIRE_FIELDS[-1], WIRE_FIELDS[-2])}, None)

    # Stop just inside each value's opening quote, every earlier field weak.
    def probe(contract, status, field):
        document = {**({'status': status} if status else {}), **WEAK}
        head = json.dumps(document, indent=2).split(f'"{field}": "')[0]
        probes.append({'name': f'{status or "wire"}/{field}', 'contract': contract,
                       'text': head + f'"{field}": "', 'field': field})
    for field in WIRE_FIELDS:
        probe('v2', None, field)
        probe('v1', 'abstain', field)
        probe('v1', 'observed', field)
    return {'cases': cases, 'probes': probes}


def reachable(field, tokens):
    """Enum values some allowed next token starts; any other token is an error."""
    values = set()
    for token in tokens:
        matches = {value for value in VALUES[field] if token
                   and ((value + '"').startswith(token) or token.startswith(value + '"'))}
        if not matches:
            raise ValueError(f'mask allows a non-enum token: {field}/{token!r}')
        values |= matches
    return values


def audit(plan, result):
    rows = {(r['contract'], r['case']): r for r in result['results']}
    probes = {(p['contract'], p['probe']): p for p in result['probes']}
    if (len(rows) != len(result['results']) or len(probes) != len(result['probes'])
            or set(rows) != {(c['contract'], c['name']) for c in plan['cases']}
            or set(probes) != {(p['contract'], p['name']) for p in plan['probes']}):
        raise ValueError('missing or duplicate replay rows')
    counts = {'accepted': 0, 'rejected': 0}
    reported = {}
    for case in plan['cases']:
        row = rows[case['contract'], case['name']]
        if row['fast_forward_accepted'] != row['accepted']:
            raise ValueError('fast-forward changes the verdict: ' + case['name'])
        if case['expected'] is None:
            reported[case['name']] = {'engine_accepts': row['accepted'],
                                      'binder_accepts': case['binder_accepts']}
        elif row['accepted'] != case['expected']:
            raise ValueError('native replay mismatch: ' + case['name'])
        counts['accepted' if row['accepted'] else 'rejected'] += 1
    open_fields = {'wire': 0, 'abstain': 0, 'observed': 0}
    for probe in plan['probes']:
        row = probes[probe['contract'], probe['name']]
        if row['allowed_count'] != len(row['allowed_tokens']):
            raise ValueError('probe token list is truncated: ' + probe['name'])
        field = probe['field']
        values = reachable(field, row['allowed_tokens'])
        wiped = probe['name'].startswith('abstain/')
        if values != ({WEAK[field]} if wiped else VALUES[field]):
            raise ValueError(f"wrong next values: {probe['contract']}/{probe['name']}")
        open_fields[probe['name'].split('/')[0]] += values == VALUES[field]
    return {'state': 'pass', 'cases': len(plan['cases']), **counts,
            'mask_probes': len(plan['probes']), 'reported_only': reported,
            'v2_fields_open_after_weak_values': open_fields['wire'],
            'v1_fields_open_after_status_abstain': open_fields['abstain'],
            'v1_fields_open_after_status_observed': open_fields['observed'],
            'scope': SCOPE}


def tree_sha(root):
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob('*') if p.is_file() and p.name[:2] != '._'):
        digest.update(f'{path.relative_to(root)}\0{sha(path)}\n'.encode())
    return digest.hexdigest()


def build():
    if STAGE.exists():
        raise SystemExit('stage exists; inspect before retry')
    if sha(METALLIB) != EXPECTED_METALLIB:
        raise SystemExit('Metal library changed')
    sources = STAGE / 'Sources' / NAME
    for path in (sources, STAGE / 'tokenizer', STAGE / 'evidence', STAGE / 'tmp'):
        path.mkdir(parents=True)
    for name in SOURCES:
        shutil.copyfile(REPO / 'tools/stage_a_vlm' / name, sources / name)
    for name in TOKENIZER_FILES:
        shutil.copyfile(MODEL / name, STAGE / 'tokenizer' / name)
    (STAGE / 'Package.swift').write_text(f'''// swift-tools-version: 6.2
import PackageDescription
let package = Package(name: "{NAME}", platforms: [.macOS(.v14)],
 dependencies: [.package(path: "../stage-a-guided-choice-trace-v1/packages/mlx-swift-lm"),
                .package(path: "../stage-a-guided-choice-trace-v1/packages/mlx-swift"),
                .package(path: "../stage-a-tokenizer-1.3.0-v3/packages/swift-transformers")],
 targets: [.executableTarget(name: "{NAME}", dependencies: [
             .product(name: "MLXLMCommon", package: "mlx-swift-lm"),
             .product(name: "MLXGuidedGeneration", package: "mlx-swift-lm"),
             .product(name: "Tokenizers", package: "swift-transformers")])])
''')
    env = {**os.environ, 'DEVELOPER_DIR': str(XCODE), 'TMPDIR': str(STAGE / 'tmp') + '/',
           'XDG_CACHE_HOME': str(STAGE / 'cache'),
           'CLANG_MODULE_CACHE_PATH': str(STAGE / 'cache/clang')}
    swift = XCODE / 'Toolchains/XcodeDefault.xctoolchain/usr/bin/swift'
    options = ['--package-path', STAGE, '--scratch-path', STAGE / 'scratch',
               '--cache-path', STAGE / 'cache', '--config-path', STAGE / 'config',
               '--security-path', STAGE / 'security', '--disable-sandbox']
    start = time.monotonic()
    graph = subprocess.run([*SANDBOX, swift, 'package', *options, 'show-dependencies',
                            '--format', 'json'], cwd=STAGE, env=env, capture_output=True,
                           text=True, timeout=90)
    (STAGE / 'graph.log').write_text(graph.stderr)
    if graph.returncode or '"url": "http' in graph.stdout or '"url":"http' in graph.stdout:
        raise SystemExit('offline package graph failed; inspect graph.log')
    with (STAGE / 'build.log').open('w') as output:
        result = subprocess.run([*SANDBOX, swift, 'build', *options, '--skip-update',
                                 '--build-system', 'native', '--product', NAME, '--jobs', '2'],
                                cwd=STAGE, env=env, stdout=output, stderr=subprocess.STDOUT,
                                timeout=1800)
    if result.returncode:
        raise SystemExit(f'offline build failed: {result.returncode}; inspect build.log')
    version = subprocess.run([swift, '--version'], env=env, capture_output=True, text=True)
    libraries = {'replay': ROOT / 'build/stage-a-guided-choice-trace-v1/packages',
                 'adapter': ROOT / 'build/stage-a-qwen-pillow-packages-v1'}
    (STAGE / 'status.json').write_text(json.dumps({
        'state': 'success', 'build_seconds': round(time.monotonic() - start, 1),
        'swift_version': version.stdout.splitlines()[0],
        'binary_sha256': sha(STAGE / 'scratch/debug' / NAME),
        'metallib_sha256': EXPECTED_METALLIB,
        'source_sha256': {'tools/stage_a_vlm/' + n: sha(sources / n) for n in SOURCES},
        'tokenizer_sha256': {n: sha(STAGE / 'tokenizer' / n) for n in TOKENIZER_FILES},
        'engine_tree_sha256': {f'{name}/{part}': tree_sha(root / 'mlx-swift-lm/Libraries' / part)
                               for name, root in libraries.items()
                               for part in ('MLXCXGrammar', 'MLXGuidedGeneration')},
    }, indent=2) + '\n')
    print('built', STAGE.name)


def run():
    built = json.loads((STAGE / 'status.json').read_text())
    binary = STAGE / 'scratch/debug' / NAME
    if sha(binary) != built['binary_sha256']:
        raise SystemExit('build identity mismatch')
    for name, digest in built['source_sha256'].items():
        if sha(REPO / name) != digest:
            raise SystemExit('source changed since build: ' + name)
    evidence = STAGE / 'evidence'
    if (evidence / 'run.json').exists():
        raise SystemExit('replay exists; no automatic retry')
    (evidence / 'plan.json').write_text(json.dumps(prepare_plan(), indent=2) + '\n')
    start = time.monotonic()
    with (evidence / 'result.json').open('wb') as out, (evidence / 'stderr.log').open('wb') as err:
        result = subprocess.run([*SANDBOX, binary, STAGE / 'tokenizer', SCHEMAS['v1'], SCHEMAS['v2'],
                                 evidence / 'plan.json'], stdout=out, stderr=err, timeout=300,
                                env={**os.environ, 'TMPDIR': str(STAGE / 'tmp') + '/'})
    record = {'returncode': result.returncode,
              'elapsed_seconds': round(time.monotonic() - start, 3),
              'peak_rss_bytes': resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
    (evidence / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))
    return result.returncode


def write_evidence():
    evidence = STAGE / 'evidence'
    plan = json.loads((evidence / 'plan.json').read_text())
    if plan != prepare_plan():
        raise SystemExit('replayed plan differs from the current plan')
    result = json.loads((evidence / 'result.json').read_text())
    report = audit(plan, result)
    for version, schema in result['compiled_schema'].items():
        checked_in = REPO / f'docs/experiments/stage-a-grammar-compiled-{version}.json'
        if schema + '\n' != checked_in.read_text():
            raise SystemExit('replayed schema differs from checked-in ' + version)
    cases = {(c['contract'], c['name']): c for c in plan['cases']}
    for row in result['results']:
        case = cases[row['contract'], row['case']]
        row.update(expected=case['expected'], binder_accepts=case['binder_accepts'])
    EVIDENCE.write_text(json.dumps({
        'audit': report, 'run': json.loads((evidence / 'run.json').read_text()),
        'build': json.loads((STAGE / 'status.json').read_text()),
        'inputs_sha256': {str(p.relative_to(REPO)): sha(p) for p in (
            *SCHEMAS.values(), Path(__file__).resolve(),
            REPO / 'src/aegis360/stage_a_observation_v2.py')},
        'artifacts_sha256': {n: sha(evidence / n) for n in ('plan.json', 'result.json')},
        'fast_forward_disagreements': result['fast_forward_disagreements'],
        'results': result['results'], 'probes': result['probes'],
    }, indent=1, sort_keys=True) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    steps = {'build': build, 'run': run, 'audit': write_evidence}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit('usage: replay_stage_a_grammar_contract_v2.py {build,run,audit}')
    raise SystemExit(steps[sys.argv[1]]())

#!/usr/bin/env python3
"""One frozen control via the original retained native restricted runner."""
import hashlib
import json
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'src'))
from aegis360.sparse_story_backend_facade import open_seatbelt_backend_binding
from aegis360.sparse_story_batch_policy import _open_batch_policy_candidate
from aegis360.sparse_story_raw_probe_transport import _NativeLaunchLedger, _run_native_process
from aegis360.sparse_story_runner_contract import build_runner_policy
from aegis360.sparse_story_semantics import _strict_raw, derive_event_class
from aegis360.stage_a_six_row_receipt import validate_receipt
from aegis360.stage_a_row_role_receipt import validate_role_receipt, validate_fields
from run_stage_a_guided_real_smoke_v3 import RuntimeMonitor, swap_bytes, thermal_state

ROOT = Path('/Volumes/T7/aegis-360-items')
STAGE = ROOT/'build/stage-a-qwen-occlusion-controls-v1'
BUILD = ROOT/'build/stage-a-qwen-repaired-adapter-v1'
LAUNCHERS = ROOT/'build/stage-a-native-launcher-assets-v1'
MODEL = ROOT/'build/stage-a-qwen8b-model-runtime-v1'
PROMPT = ROOT/'build/stage-a-frozen-assets-v1/prompt_schema'
# Preserve the initial no-inference probe with incorrect scratch modes.
RUNS = ROOT/'build/stage-a-qwen-repaired-controls-v1/runs'
FROZEN = REPO/'docs/experiments/stage-a-qwen-repaired-controls-freeze-v1.json'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def manifest(name):
    return json.loads((REPO/'docs/experiments'/f'{name}.json').read_text())


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('static','rotation','scene','artifact','palette') or sys.argv[2] not in ('probe','probe-read','probe-model','probe-network','probe-write','first','repeat'):
        raise SystemExit('usage: run_stage_a_qwen_six_row_control.py static|rotation|scene|artifact|palette probe|first|repeat')
    case, serial = sys.argv[1:]
    is_probe = serial.startswith('probe')
    load_result = ROOT/'build/stage-a-qwen8b-load-v1/runs/static/first/result.json'
    if not load_result.is_file() or json.loads(load_result.read_text()).get('state') != 'pass':
        raise SystemExit('bounded 8B load prerequisite has not passed')
    frozen = json.loads(FROZEN.read_text())
    if sha(load_result) != frozen['load_result_sha256'] or json.loads(load_result.read_text()).get('freeze_sha256') != frozen['load_freeze_sha256']:
        raise SystemExit('bounded 8B load lineage changed')
    parity = ROOT/'build/stage-a-pixel-parity-v2/audit.json'
    if sha(parity) != frozen['pixel_audit_sha256'] or json.loads(parity.read_text())['state'] != 'pass':
        raise SystemExit('pixel comparison prerequisite changed')
    for path, digest in frozen['source_sha256'].items():
        if sha(REPO/path) != digest:
            raise SystemExit('frozen source changed: '+path)
    if sha(STAGE/'manifest.json') != frozen['controls_manifest_sha256']:
        raise SystemExit('control manifest changed')
    for name, key in (('stage-a-qwen8b-model-v1-manifest', 'model_manifest_sha256'),
                      ('stage-a-frozen-prompt-manifest-v1', 'prompt_manifest_sha256')):
        if sha(REPO/'docs/experiments'/f'{name}.json') != frozen[key]:
            raise SystemExit('frozen model or prompt manifest changed')
    if sha(STAGE/'blind-review.json') != frozen['blind_review_sha256'] or json.loads((STAGE/'blind-review.json').read_text())['state'] != 'pass':
        raise SystemExit('blind review prerequisite failed')
    rows = json.loads((STAGE/'manifest.json').read_text())['cases']
    selected = next(r for r in rows if r['case'] == case)
    if not is_probe:
        schedule = [tuple(x) for x in frozen['call_sequence']]
        required = schedule[:schedule.index((case, serial))]
        for previous, run in required:
            previous_result = RUNS/previous/run/'result.json'
            if not previous_result.is_file() or json.loads(previous_result.read_text())['state'] != 'pass':
                raise SystemExit('prerequisite control has not passed')
        for probe_name in ('probe','probe-read','probe-model','probe-network','probe-write'):
            probe = RUNS/'static'/probe_name/'result.json'
            if not probe.is_file() or json.loads(probe.read_text())['state'] != 'probe_pass':
                raise SystemExit('restricted no-model probe has not passed: '+probe_name)
    source = STAGE/case
    if sha(source/'private-input.json') != selected['private_input_sha256'] or sha(source/'media-result.json') != selected['media_result_sha256']:
        raise SystemExit('control lineage changed')
    gate = json.loads((source/'private-input.json').read_text())
    refs = [r['media_ref'] for r in gate['index']['packets'][0]['projection']['rows']]
    payloads = [(ref,(source/'raw'/f'row-{n+1:02d}.png').read_bytes()) for n,ref in enumerate(refs)]
    if [sha(source/'bundle'/ref) for ref in refs] != selected['image_sha256s']:
        raise SystemExit('control image changed')
    baseline = swap_bytes(); thermal = thermal_state()
    if baseline is None or thermal in ('serious','critical'):
        raise SystemExit('resource monitor unavailable or host hot')
    out = RUNS/case/serial
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    scratch = out/'scratch';scratch.mkdir(mode=0o700)
    for name in ('home','tmp'):
        (scratch/name).mkdir(mode=0o700)
    started = time.monotonic()
    result = {'state':'running','case':case,'serial':serial,'invocations':0,
              'baseline_swap_bytes':baseline,'baseline_thermal':thermal,
              'freeze_sha256':sha(FROZEN)}
    (out/'result.json').write_text(json.dumps(result,indent=2))
    try:
        with open_seatbelt_backend_binding(
            launcher_root=LAUNCHERS/'launcher',
            precommitted_launcher_manifest=manifest('stage-a-native-launcher-manifest-v1'),
            adapter_runtime_root=BUILD/'runtime',
            precommitted_adapter_runtime_manifest=frozen['runtime_manifest'],
            forbidden_exec_sentinel_runtime_root=LAUNCHERS/'sentinel',
            precommitted_forbidden_exec_sentinel_manifest=manifest('stage-a-native-sentinel-manifest-v1'),
        ) as facade:
            backend = facade.canonical_manifest_bytes()
            candidate = _open_batch_policy_candidate(facade=facade,
                bundle_root=source/'bundle', **gate, payloads=payloads,
                media_result_bytes=(source/'media-result.json').read_bytes(),
                model_root=MODEL, model_manifest=manifest('stage-a-qwen8b-model-v1-manifest'),
                prompt_root=PROMPT, prompt_manifest=manifest('stage-a-frozen-prompt-manifest-v1'),
                scratch_root=scratch, private_home=scratch/'home', private_tmpdir=scratch/'tmp',
                runner_policy=build_runner_policy(backend_manifest_sha256=hashlib.sha256(backend).hexdigest()))
            try:
                request = candidate._request_bytes
                (out/'request.json').write_bytes(request)
                (out/'backend-manifest.json').write_bytes(backend)
                ledger = _NativeLaunchLedger(candidate)
                monitor = RuntimeMonitor(ledger, baseline)
                monitor.peak_thermal = thermal
                suffix = ()
                # The native probe dispatch uses '--' as its argument separator.
                if serial == 'probe':
                    suffix = ('--aegis-synthetic-case','environment_exact','--',str(scratch/'home'),str(scratch/'tmp'))
                elif serial == 'probe-read':
                    if not (REPO/'prompts/sparse-story-stage-a-v1/prompt.txt').is_file():
                        raise ValueError('read-denial sentinel missing')
                    suffix = ('--aegis-synthetic-case','repository_read_denied','--',str(REPO/'prompts/sparse-story-stage-a-v1/prompt.txt'))
                elif serial == 'probe-model':
                    suffix = ('--aegis-synthetic-case','model_read_allowed','--',str(MODEL/'config.json'),'hex:'+(MODEL/'config.json').read_bytes()[:64].hex())
                elif serial == 'probe-network':
                    suffix = ('--aegis-synthetic-case','network_ipv4_denied','--','1')
                elif serial == 'probe-write':
                    suffix = ('--aegis-synthetic-case','scratch_write_allowed','--',str(scratch/'probe-marker'))
                warning = f'sandbox_extension_issue_file failed for {BUILD / "runtime"}: 1 (Operation not permitted)\n'.encode()
                monitor.start()
                try:
                    capture = _run_native_process(candidate,suffix,
                        postvalidate=candidate.invocation_binding_sha256,
                        request_bytes=request,launch_ledger=ledger,allowed_stderr=warning)
                finally:
                    monitor.finish()
                (out/'stdout.bin').write_bytes(capture.stdout)
                (out/'stderr.bin').write_bytes(capture.stderr)
                result.update(invocations=ledger.count, returncode=capture.returncode,
                    completed=capture.completed, group_gone=capture.group_gone,
                    postcheck_passed=capture.postcheck_passed, reason=capture.reason,
                    transport_failure_flags=capture.transport_failure_flags,
                    monitor_stop_reason=monitor.stop_reason, peak_sampled_rss_bytes=monitor.peak_rss,
                    peak_swap_bytes=monitor.peak_swap, peak_thermal=monitor.peak_thermal,
                    stdout_sha256=hashlib.sha256(capture.stdout).hexdigest(),
                    request_sha256=hashlib.sha256(request).hexdigest())
                if not capture.completed or monitor.stop_reason or ledger.count != 1:
                    raise ValueError('restricted native execution failed')
                if is_probe:
                    if serial == 'probe-write' and (scratch/'probe-marker').read_bytes() != b'synthetic-scratch-write-v1':
                        raise ValueError('scratch marker mismatch')
                    result['state']='probe_pass'
                else:
                    receipt=json.loads((scratch/'input-receipt.json').read_text())
                    validate_receipt(receipt,selected['image_sha256s'])
                    validate_role_receipt(json.loads((scratch/'row-role-receipt.json').read_text()), receipt, (PROMPT/'prompt.txt').read_text())
                    metrics=json.loads((scratch/'stage-a-guided-metrics.json').read_text())
                    for key in ('peak_active_bytes','final_active_bytes','final_cache_bytes'):
                        if type(metrics.get(key)) is not int or metrics[key]<0:
                            raise ValueError('missing MLX memory metric')
                    if metrics['peak_active_bytes'] < metrics['final_active_bytes']:
                        raise ValueError('inconsistent MLX peak metric')
                    result.update(input_receipt=receipt,mlx_metrics=metrics)
                    if monitor.peak_rss <= 0:
                        raise ValueError('no valid RSS sample; resource gate unverified')
                    raw_observation=_strict_raw(capture.stdout)
                    observed=derive_event_class(raw_observation)
                    field_matches=validate_fields(raw_observation,selected['expected_fields'])
                    result.update(observed=observed,expected=selected['expected'])
                    identical = serial != 'repeat' or capture.stdout == (RUNS/case/'first/stdout.bin').read_bytes()
                    result.update(identical_repeat=identical,
                        field_matches=field_matches, state='pass' if observed==selected['expected'] and identical and field_matches else 'reject')
            finally:
                candidate.close()
    except Exception as error:
        result.update(state='invalid',error_type=type(error).__name__,error=str(error))
    finally:
        result['elapsed_seconds']=round(time.monotonic()-started,3)
        (out/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps(result,sort_keys=True))
    return 0 if result['state'] in ('pass','probe_pass') else 1

if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""One held-out observation. Operational failure stops; a semantic miss does not.

`run-all` walks the frozen order. This prep phase must not invoke it on the 40 cases.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
sys.path.insert(0, str(REPO / 'scripts'))
from aegis360.sparse_story_backend_facade import open_seatbelt_backend_binding
from aegis360.sparse_story_batch_policy import _open_batch_policy_candidate
from aegis360.sparse_story_raw_probe_transport import _NativeLaunchLedger, _TIMEOUT_NS, _run_native_process
from aegis360.sparse_story_runner_contract import build_runner_policy
from aegis360.stage_a_row_role_receipt import validate_role_receipt
from aegis360.stage_a_six_row_receipt import validate_receipt
from run_stage_a_guided_real_smoke_v3 import MAX_RSS_BYTES, MAX_SWAP_DELTA, RuntimeMonitor, swap_bytes, thermal_state
import audit_stage_a_factorial_heldout_run as audit

ROOT = audit.ROOT
STAGE = audit.STAGE
BUILD = ROOT / 'build/stage-a-qwen-repaired-adapter-v1'
LAUNCHERS = ROOT / 'build/stage-a-native-launcher-assets-v1'
MODEL = ROOT / 'build/stage-a-qwen-model-runtime-v1'
PROMPT = STAGE / 'prompt_schema'


def assert_process_limits():
    if (MAX_SWAP_DELTA != audit.SWAP_STOP or MAX_RSS_BYTES != audit.RSS_STOP
            or _TIMEOUT_NS != 120_000_000_000):
        raise SystemExit('shared monitor limits diverged from the held-out freeze')


def root_free_report():
    result = subprocess.run(['/bin/df', '-g', '/'], capture_output=True, text=True, timeout=5)
    if result.returncode != 0 or not result.stdout.strip():
        raise SystemExit('root free check failed')
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    header = lines[0].split()
    if 'Available' not in header:
        raise SystemExit('df header has no Available column')
    available = int(lines[-1].split()[header.index('Available')])
    return available, result.stdout


def host_snapshot():
    swap = subprocess.run(['/usr/sbin/sysctl', 'vm.swapusage'],
                          capture_output=True, text=True, timeout=5)
    pressure = subprocess.run(['/usr/bin/memory_pressure'],
                              capture_output=True, text=True, timeout=5)
    if swap.returncode != 0 or pressure.returncode != 0:
        raise SystemExit('host memory snapshot failed')
    return swap.stdout, pressure.stdout


def manifest_case(stage, case):
    manifest = audit.read(Path(stage) / 'manifest.json')
    return manifest, next(row for row in manifest['cases'] if row['opaque_id'] == case)


def verify_packet_lineage(stage, case, selected, frozen):
    source = Path(stage) / 'inputs' / case
    early = (audit.SNAPSHOT / case / 'early.png').read_bytes()
    late = (audit.SNAPSHOT / case / 'late.png').read_bytes()
    if hashlib.sha256(early).hexdigest() != frozen['blind_snapshot_png_sha256'][f'{case}/early.png']:
        raise SystemExit('source early hash changed')
    if hashlib.sha256(late).hexdigest() != frozen['blind_snapshot_png_sha256'][f'{case}/late.png']:
        raise SystemExit('source late hash changed')
    if hashlib.sha256(early).hexdigest() != selected['source_early_sha256']:
        raise SystemExit('manifest early hash changed')
    if hashlib.sha256(late).hexdigest() != selected['source_late_sha256']:
        raise SystemExit('manifest late hash changed')
    gate_bytes = (source / 'private-input.json').read_bytes()
    if hashlib.sha256(gate_bytes).hexdigest() != selected['private_input_sha256']:
        raise SystemExit('control lineage changed')
    if hashlib.sha256((source / 'media-result.json').read_bytes()).hexdigest() != selected['media_result_sha256']:
        raise SystemExit('control lineage changed')
    import prepare_stage_a_factorial_heldout_run as prepare
    prepare.assert_packet(source, early, late, json.loads(gate_bytes))


def dry_run():
    frozen = audit.load_freeze()
    assert_process_limits()
    present = audit.existing_runs(STAGE, frozen) if (STAGE / 'manifest.json').is_file() else set()
    once_dirs = sorted(case for case, serial in present if serial == 'once')
    probe_dirs = sorted(f'{case}/{serial}' for case, serial in present if serial in audit.PROBES)
    model_calls = 0
    for case, serial in present:
        if serial != 'once':
            continue
        result_path = STAGE / 'runs' / case / 'once' / 'result.json'
        if result_path.is_file() and audit.read(result_path).get('state') == 'observation_complete':
            model_calls += 1
    pending = [list(item) for item in audit.schedule_of(frozen) if item not in present]
    report = {
        'inference_started': bool(once_dirs) or model_calls > 0,
        'model_calls': model_calls,
        'once_run_dirs': once_dirs,
        'pending_count': len(pending),
        'probe_dirs': probe_dirs,
        'state': 'dry_run',
    }
    print(json.dumps(report, sort_keys=True))
    return 0


def _manifest_json(name):
    return json.loads((REPO / 'docs/experiments' / f'{name}.json').read_text())


def _probe_suffix(serial, scratch):
    if serial == 'probe':
        return ('--aegis-synthetic-case', 'environment_exact', '--',
                str(scratch / 'home'), str(scratch / 'tmp'))
    if serial == 'probe-read':
        sentinel = REPO / 'prompts/sparse-story-stage-a-v1/prompt.txt'
        if not sentinel.is_file():
            raise ValueError('read-denial sentinel missing')
        return ('--aegis-synthetic-case', 'repository_read_denied', '--', str(sentinel))
    if serial == 'probe-model':
        return ('--aegis-synthetic-case', 'model_read_allowed', '--',
                str(MODEL / 'config.json'), 'hex:' + (MODEL / 'config.json').read_bytes()[:64].hex())
    if serial == 'probe-network':
        return ('--aegis-synthetic-case', 'network_ipv4_denied', '--', '1')
    if serial == 'probe-write':
        return ('--aegis-synthetic-case', 'scratch_write_allowed', '--', str(scratch / 'probe-marker'))
    return ()


def execute_one(case, serial, stage=STAGE):
    frozen = audit.load_freeze()
    assert_process_limits()
    audit.admit(case, serial, stage, frozen)
    _manifest, selected = manifest_case(stage, case)
    verify_packet_lineage(stage, case, selected, frozen)
    free_gib, df_text = root_free_report()
    if free_gib * audit.GIB < frozen['stops']['root_free_minimum_bytes']:
        raise SystemExit(f'root free {free_gib} GiB is below 10')
    swap_text, pressure_text = host_snapshot()
    baseline = swap_bytes()
    thermal = thermal_state()
    if baseline is None or thermal in ('serious', 'critical'):
        raise SystemExit('resource monitor unavailable or host hot')
    source = Path(stage) / 'inputs' / case
    gate = json.loads((source / 'private-input.json').read_text())
    refs = [row['media_ref'] for row in gate['index']['packets'][0]['projection']['rows']]
    payloads = [(ref, (source / 'bundle' / ref).read_bytes()) for ref in refs]
    out = Path(stage) / 'runs' / case / serial
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    scratch = out / 'scratch'
    scratch.mkdir(mode=0o700)
    for name in ('home', 'tmp'):
        (scratch / name).mkdir(mode=0o700)
    started = time.monotonic()
    is_probe = serial in audit.PROBES
    result = {
        'baseline_swap_bytes': baseline,
        'baseline_thermal': thermal,
        'case': case,
        'freeze_sha256': audit.SEAL,
        'host_memory_pressure': pressure_text,
        'host_vm_swapusage': swap_text,
        'invocations': 0,
        'root_free_df': df_text,
        'root_free_gib': free_gib,
        'serial': serial,
        'state': 'running',
    }
    (out / 'result.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    try:
        with open_seatbelt_backend_binding(
            launcher_root=LAUNCHERS / 'launcher',
            precommitted_launcher_manifest=_manifest_json('stage-a-native-launcher-manifest-v1'),
            adapter_runtime_root=BUILD / 'runtime',
            precommitted_adapter_runtime_manifest=frozen['runtime_manifest'],
            forbidden_exec_sentinel_runtime_root=LAUNCHERS / 'sentinel',
            precommitted_forbidden_exec_sentinel_manifest=_manifest_json('stage-a-native-sentinel-manifest-v1'),
        ) as facade:
            backend = facade.canonical_manifest_bytes()
            candidate = _open_batch_policy_candidate(
                facade=facade, bundle_root=source / 'bundle',
                index=gate['index'], private_packets=gate['private_packets'],
                ordered_private_packet_sha256s=gate['ordered_private_packet_sha256s'],
                salt_hex=gate['salt_hex'], payloads=payloads,
                media_result_bytes=(source / 'media-result.json').read_bytes(),
                model_root=MODEL, model_manifest=_manifest_json('stage-a-qwen-model-v1-manifest'),
                prompt_root=PROMPT, prompt_manifest=json.loads((STAGE / 'prompt-manifest.json').read_text()),
                scratch_root=scratch, private_home=scratch / 'home', private_tmpdir=scratch / 'tmp',
                runner_policy=build_runner_policy(
                    backend_manifest_sha256=hashlib.sha256(backend).hexdigest()))
            try:
                request = candidate._request_bytes
                (out / 'request.json').write_bytes(request)
                (out / 'backend-manifest.json').write_bytes(backend)
                ledger = _NativeLaunchLedger(candidate)
                monitor = RuntimeMonitor(ledger, baseline)
                monitor.peak_thermal = thermal
                warning = (f'sandbox_extension_issue_file failed for {BUILD / "runtime"}: '
                           '1 (Operation not permitted)\n').encode()
                monitor.start()
                try:
                    capture = _run_native_process(
                        candidate, _probe_suffix(serial, scratch),
                        postvalidate=candidate.invocation_binding_sha256,
                        request_bytes=request, launch_ledger=ledger, allowed_stderr=warning)
                finally:
                    monitor.finish()
                (out / 'stdout.bin').write_bytes(capture.stdout)
                (out / 'stderr.bin').write_bytes(capture.stderr)
                result.update(
                    completed=capture.completed, group_gone=capture.group_gone,
                    invocations=ledger.count, monitor_stop_reason=monitor.stop_reason,
                    peak_sampled_rss_bytes=monitor.peak_rss, peak_swap_bytes=monitor.peak_swap,
                    peak_thermal=monitor.peak_thermal, postcheck_passed=capture.postcheck_passed,
                    reason=capture.reason, returncode=capture.returncode,
                    stdout_sha256=hashlib.sha256(capture.stdout).hexdigest(),
                    transport_failure_flags=capture.transport_failure_flags)
                if (not capture.completed or not capture.group_gone or not capture.postcheck_passed
                        or capture.returncode != 0 or capture.transport_failure_flags
                        or monitor.stop_reason or ledger.count != 1):
                    raise ValueError('restricted native execution failed')
                if is_probe:
                    if serial == 'probe-write' and (scratch / 'probe-marker').read_bytes() != b'synthetic-scratch-write-v1':
                        raise ValueError('scratch marker mismatch')
                    result['state'] = 'probe_pass'
                else:
                    receipt = json.loads((scratch / 'input-receipt.json').read_text())
                    validate_receipt(receipt, selected['image_sha256s'])
                    validate_role_receipt(
                        json.loads((scratch / 'row-role-receipt.json').read_text()),
                        receipt, (PROMPT / 'prompt.txt').read_text())
                    metrics = json.loads((scratch / 'stage-a-guided-metrics.json').read_text())
                    for key in ('peak_active_bytes', 'final_active_bytes', 'final_cache_bytes'):
                        if type(metrics.get(key)) is not int or metrics[key] < 0:
                            raise ValueError('missing MLX memory metric')
                    if metrics['peak_active_bytes'] < metrics['final_active_bytes']:
                        raise ValueError('inconsistent MLX peak metric')
                    if monitor.peak_rss <= 0:
                        raise ValueError('no valid RSS sample')
                    if monitor.peak_rss > audit.RSS_STOP:
                        raise ValueError('rss limit')
                    if monitor.peak_swap - baseline > audit.SWAP_STOP:
                        raise ValueError('swap limit')
                    compared = audit.compare_stdout(capture.stdout, selected)
                    result.update(semantic_match=compared['semantic_match'],
                                  foreground_correct=compared['foreground_correct'],
                                  observed_class=compared['observed_class'])
                    result['state'] = 'observation_complete'
            finally:
                candidate.close()
    except Exception as error:
        result.update(state='invalid', error_type=type(error).__name__, error=str(error))
    finally:
        result['elapsed_seconds'] = round(time.monotonic() - started, 3)
        (out / 'result.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        print(json.dumps({key: result[key] for key in sorted(result)
                          if key not in ('host_memory_pressure', 'host_vm_swapusage', 'root_free_df')},
                         sort_keys=True))
    return 0 if result['state'] in ('observation_complete', 'probe_pass') else 1


def main():
    if len(sys.argv) == 2 and sys.argv[1] == 'dry-run':
        return dry_run()
    if len(sys.argv) == 2 and sys.argv[1] == 'run-all':
        frozen = audit.load_freeze()
        outcome = audit.run_remaining(STAGE, frozen, execute_one)
        print(json.dumps(outcome, sort_keys=True))
        return 0 if not outcome['stopped'] else 1
    if len(sys.argv) != 3:
        raise SystemExit(
            'usage: run_stage_a_factorial_heldout.py dry-run | run-all | '
            'CASE once|probe|probe-read|probe-model|probe-network|probe-write')
    case, serial = sys.argv[1:]
    if serial == 'once' or serial in audit.PROBES:
        return execute_one(case, serial)
    raise SystemExit('unknown serial')


if __name__ == '__main__':
    sys.exit(main())

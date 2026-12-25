#!/usr/bin/env python3
"""One 8B diagnostic v3 observation; operational failure stops, semantic miss is retained."""
import hashlib
import json
import os
import signal
import subprocess
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'src'))
from aegis360.sparse_story_backend_facade import open_seatbelt_backend_binding
from aegis360.sparse_story_batch_policy import _open_batch_policy_candidate
from aegis360.sparse_story_raw_probe_transport import _NativeLaunchLedger, _TIMEOUT_NS, _run_native_process
from aegis360.sparse_story_runner_contract import build_runner_policy
from aegis360.sparse_story_semantics import _strict_raw, derive_event_class
from aegis360.stage_a_six_row_receipt import validate_receipt
from aegis360.stage_a_row_role_receipt import validate_role_receipt, validate_fields
from run_stage_a_guided_real_smoke_v3 import MAX_RSS_BYTES, MAX_SWAP_DELTA, RuntimeMonitor, swap_bytes, thermal_state

ROOT = Path('/Volumes/T7/aegis-360-items')
BUILD = ROOT/'build/stage-a-qwen-repaired-adapter-v1'
LAUNCHERS = ROOT/'build/stage-a-native-launcher-assets-v1'
from audit_stage_a_qwen8b_visible_state_diagnostic_v3 import (
    ORDER, PROBES, STAGE, FREEZE, MODEL, admit, audit_run, compare, existing_runs,
    host_snapshot, require_launch_room, top_rss, verify_inputs,
)
PROMPT = STAGE/'prompt_schema'
# Preserve the initial no-inference probe with incorrect scratch modes.
RUNS = STAGE/'runs'
FROZEN = FREEZE


SWAP_RISE_LIMIT = 8 * 1024**3


def enforce_limits(frozen):
    stops = frozen['stops']
    if (stops['wall_seconds'] != 120 or _TIMEOUT_NS != 120_000_000_000
            or stops['sampled_rss_bytes'] != MAX_RSS_BYTES or MAX_RSS_BYTES != 8 * 1024**3
            or stops['host_swap_rise_bytes'] != SWAP_RISE_LIMIT or SWAP_RISE_LIMIT != 8589934592
            or stops['thermal'] != ['serious', 'critical'] or frozen.get('retries') != 0):
        raise SystemExit('enforced limits do not match the freeze')


class DiagnosticMonitor(RuntimeMonitor):
    """Same sampler as RuntimeMonitor, with the frozen 8 GiB rise instead of the shared 5 GiB."""

    def __init__(self, ledger, baseline_swap, swap_rise_limit):
        super().__init__(ledger, baseline_swap)
        if swap_rise_limit != SWAP_RISE_LIMIT:
            raise ValueError('swap rise limit must be 8589934592')
        self.swap_rise_limit = swap_rise_limit

    def classify(self, swap, rss, thermal):
        self.peak_swap = max(self.peak_swap, swap)
        self.peak_rss = max(self.peak_rss, rss)
        if self.peak_swap - self.baseline_swap > self.swap_rise_limit:
            self.stop_reason = 'swap_limit'
        elif self.peak_rss > MAX_RSS_BYTES:
            self.stop_reason = 'rss_limit'
        elif thermal in {'serious', 'critical'}:
            self.stop_reason = 'thermal_limit'

    def _run(self):
        order = {'nominal': 0, 'fair': 1, 'serious': 2, 'critical': 3}
        while not self.stopped.wait(2):
            event = self.ledger._event
            if event is None:
                continue
            process = event._process
            if process.returncode is not None:
                break
            try:
                swap = swap_bytes()
                if swap is None:
                    raise ValueError('swap state unavailable')
                thermal = thermal_state()
                if order[thermal] > order[self.peak_thermal]:
                    self.peak_thermal = thermal
                result = subprocess.run(['/bin/ps', '-o', 'rss=', '-p', str(process.pid)],
                                        capture_output=True, text=True, timeout=5)
                rss = 0
                if result.returncode == 0 and result.stdout.strip():
                    rss = int(result.stdout.strip()) * 1024
                self.classify(swap, rss, thermal)
            except (OSError, ValueError, subprocess.SubprocessError):
                self.stop_reason = 'monitor_failed'
            if self.stop_reason:
                try:
                    if (process.returncode is None
                            and os.getpgid(process.pid) == process.pid
                            and os.getsid(process.pid) == process.pid):
                        os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                except PermissionError:
                    self.stop_reason = 'monitor_stop_denied'
                break


def dry_run():
    frozen, _controls = verify_inputs()
    enforce_limits(frozen)
    present = existing_runs()
    schedule = [('B', probe) for probe in PROBES] + [(case, 'once') for case in ORDER]
    pending = [list(item) for item in schedule if item not in present]
    print(json.dumps({'state': 'dry_run', 'inference_started': False, 'model_calls': 0,
                      'next': pending[0] if pending else None, 'pending_count': len(pending)},
                     sort_keys=True))
    return 0


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def manifest(name):
    return json.loads((REPO/'docs/experiments'/f'{name}.json').read_text())


def main():
    if len(sys.argv) == 2 and sys.argv[1] == 'dry-run':
        return dry_run()
    if len(sys.argv) != 3:
        raise SystemExit('usage: run_stage_a_qwen8b_visible_state_diagnostic_v3.py dry-run | B|C|D|A once|probe|probe-read|probe-model|probe-network|probe-write')
    case, serial = sys.argv[1:]
    frozen, selected = admit(case, serial, STAGE, FROZEN)
    enforce_limits(frozen)
    is_probe = serial in PROBES
    source = STAGE/case
    if sha(source/'private-input.json') != selected['private_input_sha256'] or sha(source/'media-result.json') != selected['media_result_sha256']:
        raise SystemExit('control lineage changed')
    gate = json.loads((source/'private-input.json').read_text())
    refs = [r['media_ref'] for r in gate['index']['packets'][0]['projection']['rows']]
    payloads = [(ref,(source/'raw'/f'row-{n+1:02d}.png').read_bytes()) for n,ref in enumerate(refs)]
    if [sha(source/'bundle'/ref) for ref in refs] != selected['image_sha256s']:
        raise SystemExit('control image changed')
    snap = host_snapshot()
    snap['top_rss'] = top_rss()
    try:
        require_launch_room(snap)
    except SystemExit as error:
        print(json.dumps({'state': 'not_launched', 'reason': str(error), 'host_before': snap}, sort_keys=True))
        raise
    baseline = snap['swap_bytes']; thermal = snap['thermal']
    out = RUNS/case/serial
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    scratch = out/'scratch';scratch.mkdir(mode=0o700)
    for name in ('home','tmp'):
        (scratch/name).mkdir(mode=0o700)
    started = time.monotonic()
    result = {'state':'running','case':case,'serial':serial,'invocations':0,
              'baseline_swap_bytes':baseline,'baseline_thermal':thermal,
              'host_before': snap, 'freeze_sha256':sha(FROZEN)}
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
                prompt_root=PROMPT, prompt_manifest=json.loads((STAGE/'prompt-manifest.json').read_text()),
                scratch_root=scratch, private_home=scratch/'home', private_tmpdir=scratch/'tmp',
                runner_policy=build_runner_policy(backend_manifest_sha256=hashlib.sha256(backend).hexdigest()))
            try:
                request = candidate._request_bytes
                (out/'request.json').write_bytes(request)
                (out/'backend-manifest.json').write_bytes(backend)
                ledger = _NativeLaunchLedger(candidate)
                monitor = DiagnosticMonitor(ledger, baseline, frozen['stops']['host_swap_rise_bytes'])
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
                if (not capture.completed or not capture.group_gone or not capture.postcheck_passed
                        or capture.returncode != 0 or capture.transport_failure_flags
                        or monitor.stop_reason or ledger.count != 1):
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
                        raise ValueError('no valid RSS sample')
                    result.update(compare(capture.stdout, selected), state='observation_complete')
                artifacts = ['request.json', 'backend-manifest.json', 'stdout.bin', 'stderr.bin']
                if not is_probe:
                    artifacts += ['scratch/input-receipt.json', 'scratch/row-role-receipt.json',
                                  'scratch/stage-a-guided-metrics.json', 'scratch/memory-progress.jsonl']
                result['artifact_sha256'] = {name: sha(out/name) for name in artifacts}
                (out/'result.json').write_text(json.dumps(result, sort_keys=True))
                audit_run(out, selected, serial, frozen, sha(FROZEN), STAGE)
            finally:
                candidate.close()
    except Exception as error:
        result.update(state='invalid',error_type=type(error).__name__,error=str(error))
    finally:
        result['elapsed_seconds']=round(time.monotonic()-started,3)
        (out/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps(result,sort_keys=True))
    return 0 if result['state'] in ('observation_complete','probe_pass') else 1

if __name__ == '__main__':
    sys.exit(main())

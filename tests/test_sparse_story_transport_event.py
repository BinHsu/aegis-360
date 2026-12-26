"""Native Popen event and one-shot ledger checks without policy authority."""

import fcntl
import os
import signal
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aegis360.sparse_story_raw_probe_transport import (  # noqa: E402
    _NativeLaunchLedger, _NativeLaunchSpec, _RawProbeCapture,
    _run_native_process, _verify_native_launch_event,
)


class _Candidate:
    def _binding_bytes(self):
        return b"unchanged private binding"


class _Proof:
    def manifest(self):
        return None


class NativeLaunchEventTests(unittest.TestCase):
    SUFFIX = ("--aegis-synthetic-case", "fd_hygiene", "--")

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root_fd = os.open(self.directory.name, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.root_fd)
        self.candidate = _Candidate()
        self.ledger = _NativeLaunchLedger(self.candidate)
        self.proof = _Proof()

    def run_capture(self, *, code=None, ledger=None, postvalidate=lambda: None):
        # The child becomes its own group before writing. This exercises the
        # real Popen, pipe, group teardown and returned-capture path.
        code = code or ("import os,sys,time; os.setsid(); "
            "sys.stdout.write('ok'); sys.stdout.flush(); time.sleep(0.2)")
        spec = _NativeLaunchSpec((sys.executable, "-c", code),
            {"LANG": "C", "LC_ALL": "C", "TZ": "UTC", "NO_COLOR": "1"},
            b"policy", self.root_fd, self.proof, self.proof)
        with mock.patch("aegis360.sparse_story_raw_probe_transport"
                "._retained_launch_spec", return_value=spec):
            return _run_native_process(self.candidate,
                self.SUFFIX,
                postvalidate=postvalidate, request_bytes=b"",
                launch_ledger=ledger or self.ledger)

    def test_policy_waits_for_matching_session_after_group_match(self):
        getsid, write = os.getsid, os.write
        observations = []

        def observe_session(pid):
            # Simulate one stale SID after the PGID already matches.
            sid = getsid(pid) if observations else -1
            observations.append(sid == pid)
            return sid

        def checked_write(fd, data):
            self.assertEqual(observations, [False, True])
            return write(fd, data)

        with mock.patch.object(os, "getsid", side_effect=observe_session), \
                mock.patch.object(os, "write", side_effect=checked_write) as writer:
            capture = self.run_capture()
        self.assertTrue(capture.completed, capture.transport_failure_flags)
        writer.assert_called()

    def test_timeout_escalates_while_child_holds_output_open(self):
        # Bound the child lifetime even if escalation regresses. The final
        # group sweep after waitid must not count as the timeout KILL.
        code = ("import os,signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "os.setsid(); print('ready', flush=True); time.sleep(3)")
        killpg = os.killpg
        signals = []

        def signal_group(pgid, sig):
            if not waitid.called:
                signals.append((pgid, sig))
            killpg(pgid, sig)

        with mock.patch("aegis360.sparse_story_raw_probe_transport._TIMEOUT_NS",
                        1_000_000_000), \
                mock.patch("aegis360.sparse_story_raw_probe_transport._GRACE_NS",
                           50_000_000), \
                mock.patch.object(os, "waitid", wraps=os.waitid) as waitid, \
                mock.patch.object(os, "killpg", side_effect=signal_group):
            capture = self.run_capture(code=code)
        self.assertEqual(capture.stdout, b"ready\n")
        self.assertEqual([sig for _, sig in signals], [signal.SIGTERM, signal.SIGKILL])
        self.assertEqual(signals[0][0], signals[1][0])
        self.assertEqual(capture.returncode, -signal.SIGKILL)
        self.assertTrue(capture.group_gone)
        self.assertFalse(capture.completed)
        self.assertIn("timeout", capture.transport_failure_flags)
        self.assertNotIn("policy_transfer", capture.transport_failure_flags)

    def test_final_cleanup_does_not_close_reused_policy_descriptor(self):
        reused = []

        def reuse_closed_writer():
            # F_DUPFD selects an unused descriptor without replacing a live one.
            writer_fd = write.call_args.args[0]
            fd = fcntl.fcntl(self.root_fd, fcntl.F_DUPFD, writer_fd)
            reused.append(fd)
            self.assertEqual(fd, writer_fd)

        with mock.patch.object(os, "write", wraps=os.write) as write:
            capture = self.run_capture(postvalidate=reuse_closed_writer)
        self.assertTrue(capture.completed)
        try:
            self.assertTrue(os.path.samestat(os.fstat(reused[0]), os.fstat(self.root_fd)))
        finally:
            try:
                os.close(reused[0])
            except OSError:
                pass

    def test_session_observed_after_timeout_cannot_reopen_policy_writer(self):
        # Model a delayed session observation and a lost initial TERM. The
        # real child calls setsid and must still be reaped without any write.
        getpgid, kill = os.getpgid, os.kill
        term_sent = False

        def signal_child(pid, sig):
            nonlocal term_sent
            if sig == signal.SIGTERM:
                term_sent = True
                return
            kill(pid, sig)

        def observe_group(pid):
            return getpgid(pid) if term_sent else os.getpgrp()

        with mock.patch("aegis360.sparse_story_raw_probe_transport._TIMEOUT_NS", 1), \
                mock.patch.object(os, "kill", side_effect=signal_child), \
                mock.patch.object(os, "getpgid", side_effect=observe_group), \
                mock.patch.object(os, "write", wraps=os.write) as write:
            capture = self.run_capture()
        self.assertTrue(term_sent)
        write.assert_not_called()
        self.assertFalse(capture.completed)
        self.assertTrue(capture.group_gone)
        self.assertIn("timeout", capture.transport_failure_flags)
        self.assertIn("policy_transfer", capture.transport_failure_flags)
        self.assertNotIn("group_verification", capture.transport_failure_flags)

    def test_real_popen_event_binds_exact_capture_and_mode(self):
        capture = self.run_capture()
        self.assertTrue(capture.completed, capture.reason)
        self.assertEqual(self.ledger.count, 1)
        event = _verify_native_launch_event(capture,
            candidate=self.candidate, suffix=self.SUFFIX)
        self.assertIs(event, capture.launch_event)
        with self.assertRaises(ValueError):
            _verify_native_launch_event(capture,
                candidate=self.candidate,
                suffix=("--aegis-synthetic-case", "stdout_empty", "--"))
        with self.assertRaises(ValueError):
            _verify_native_launch_event(capture,
                candidate=_Candidate(), suffix=self.SUFFIX)

    def test_copied_or_fabricated_capture_has_no_launch_event_authority(self):
        capture = self.run_capture()
        with self.assertRaises(ValueError):
            _verify_native_launch_event(replace(capture, stdout=b"changed"),
                candidate=self.candidate, suffix=self.SUFFIX)
        fabricated = _RawProbeCapture(capture.stdout, capture.returncode,
            capture.group_gone, capture.completed, capture.postcheck_passed,
            capture.reason)
        with self.assertRaises(ValueError):
            _verify_native_launch_event(fabricated,
                candidate=self.candidate, suffix=self.SUFFIX)

    def test_second_launch_with_same_ledger_is_blocked_before_popen(self):
        capture = self.run_capture()
        self.assertTrue(capture.completed, capture.reason)
        with mock.patch("aegis360.sparse_story_raw_probe_transport.subprocess.Popen"
                ) as popen, self.assertRaisesRegex(ValueError, "unavailable"):
            self.run_capture()
        popen.assert_not_called()
        self.assertEqual(self.ledger.count, 1)

    def test_failed_popen_releases_reservation_without_fabricating_event(self):
        with mock.patch("aegis360.sparse_story_raw_probe_transport.subprocess.Popen",
                side_effect=OSError("controlled spawn failure")):
            with self.assertRaisesRegex(OSError, "controlled spawn failure"):
                self.run_capture()
        self.assertEqual(self.ledger.count, 0)
        self.assertIsNone(self.ledger._event)
        self.assertTrue(self.run_capture().completed)


if __name__ == "__main__":
    unittest.main()

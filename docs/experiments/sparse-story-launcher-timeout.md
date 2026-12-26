# Private launcher transport and timeout evidence

On macOS 27.2.1 arm64 with Python 3.14.11, baseline facba7f already builds
the private launch specification from the retained facade, bundle descriptor,
runtime identity and scratch paths. The coordinator frames 1–65,536 policy
bytes with an eight-byte big-endian length. The launcher checks the declared
size and SHA-256. Only the native launcher creates the session. The coordinator
must observe both PGID and SID equal to its child's PID before writing.

## Discriminating controls

- Run the updated test_sparse_story_transport_event module against facba7f.
  A delayed session observation after timeout tries to register a closed writer.
  Reusing the released descriptor with F_DUPFD during postvalidation exposes
  a second close in final cleanup. Both failed with EBADF. Marking the writer
  closed before releasing it and preventing registration after TERM fixes both.
- In a disposable source export, replace only the SID comparison in
  _run_native_process with True. The host test below forces a negative first
  SID observation. The mutant failed at the first write on the session_seen
  assertion. The unchanged check permits exact framed data through writes
  capped at 1,024 bytes each.
- The real native synthetic adapter emits a readiness line, ignores TERM
  and dies by group KILL after the grace period. The test checks the wait
  result, absence of a waitable child and absence of the process group.
  The private publisher rejects that capture even when a test double supplies
  a successful receipt rebuild. No output pair is attempted.
- A separate substitute launcher forks a pipe-holding descendant, with both
  processes ignoring TERM. Its readiness line and group disappearance test
  cleanup without assuming Seatbelt permits fork in the adapter.
- Baseline portable discovery also exposed a loopback test race. TCP connect
  can finish before nonblocking accept sees the connection. Waiting up to
  five seconds for listener readability passed 100 repetitions across IPv4,
  IPv6 and Unix sockets. Production listener checks are unchanged.

## Reproduction

Use a fresh source export and a separate temporary directory for synthetic
builds. The native builder rejects output below its source root. On this host
both directories were under ignored checkout output. The aggregate fixture
needs more than the default 256 open descriptors.

```sh
ulimit -Sn 8192
python3.14 -m unittest discover -s tests
AEGIS_RUN_HOST_OS_BACKEND_TESTS=1 AEGIS_RUN_HOST_SEATBELT_TESTS=1 \
  python3.14 -m unittest tests.test_sparse_story_native_launcher \
  tests.test_sparse_story_backend_facade tests.test_sparse_story_backend_binding \
  tests.test_sparse_story_os_backend tests.test_sparse_story_raw_probe_transport \
  tests.test_sparse_story_private_complete_host
```

The focused native case is
`RawProbeTransportHostTests.test_native_timeout_gates_policy_escalates_reaps_and_blocks_publication`
in the raw probe transport module. These observations establish private
synthetic behavior only. Public authority and Stage A acceptance remain closed.

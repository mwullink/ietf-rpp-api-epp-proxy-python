# Plan: #300 flaky test_debug_log_wire

## Tasks
- [x] Reproduce: a 6 s delay before `compose` gives 401 and the CI log lines
- [x] Fix `tests/helper/scripted_server.py`: wait 60 s for a connection; shut down the listener on exit
- [x] Check: both files that use ScriptedServer pass (7 tests); the repro with an 8 s delay now gives 200
- [~] CI green on the PR, maintainer review

## Findings
- The server stops waiting for a connection after 5 s, but the app is built after the server starts. The kernel still accepts the late connection, so the login times out (20 s) and the request gets 401.

## Decisions
- Fixed in the helper rather than in the test, so the other user (test_rri_wire_logging) is covered too.
- Branch mutex skipped: the main checkout is in use by another agent; the maintainer asked for a separate worktree.

# #294: standard logging, regex redaction of secrets, debug log on request

Branch `feature/294-logging-debug-header`.

## Decisions (maintainer, 2026-12-06)

- Header names `RPP-Debug` (request, sf-list of tokens) and `RPP-Debug-Log` (response, sf byte sequence of the gzip of
  the log lines, `;truncated` when cut to `rpp_debug_log_max_bytes`).
- Only the switch `rpp_debug_log_enabled` (default false) gates it; no further authorisation.
- Redact secrets only (EPP `pw`, `newPW`; RRI `password`, `authInfo`, `hash`), no personal data.
- Categories `wire` and `proxy`, mapped to logger names by `rpp_debug_log_categories`.
- verification-extension.md §Privacy: the "MUST NOT record ... in logs" sentence replaced by "A server that records its
  exchanges with the registry in logs handles the verification information in them as personal data: it limits access
  to those logs and how long it keeps them." (text approved).

## Design

- `registry_adapter/common/logging/redacting_filter.py`: `RedactingFilter(patterns)`, a `logging.Filter` that renders the
  message (and exception text) of a record and replaces each pattern's `secret` group with `***`.
- `registry_adapter/epp/log_redaction.py`, `registry_adapter/rri/log_redaction.py`: the patterns of each protocol.
- `rpp/http/debug_log/`: `RequestLog` (context variable, records of one request), `RequestLogHandler` (logging handler on
  the root logger, copies records of the requested loggers into the request's log), `DebugLogMiddleware` (ASGI, parses
  `RPP-Debug`, sets the log, adds `RPP-Debug-Log`), `debug_log_header` (gzip, base64, truncation).
- `settings/logging_settings.py`: `rpp_log_level`, `rpp_debug_log_enabled`, `rpp_debug_log_max_bytes`,
  `rpp_debug_log_categories`.
- `main.configure_logging`: console handler at `rpp_log_level` and the capture handler on root, both with the redacting
  filter; the loggers of the categories at DEBUG when enabled. Idempotent (compose runs per test environment).
- `loggable` removed from TCPClient, SerialSession, RriClient, `run` and its callers; `print` → loggers.

## Tasks

- [x] Issue #294, branch, mutex
- [~] Plan
- [ ] Redaction filter and patterns (tests first)
- [ ] print → logging, `loggable` removed, `uvicorn.error` loggers → `__name__`
- [ ] Settings section and configuration keys (common.yaml, deploy templates, config README)
- [ ] Debug log capture: handler, middleware, header encoding (tests first)
- [ ] Wiring in main and create_app, CORS exposed header
- [ ] Spec text in verification-extension.md, docs (security.project.md, architecture.project.md, README)
- [ ] Checks: lint-imports, unit, smoke (MTEST probe first: rri adapter changes)
- [ ] PR

## Findings

- The EPP login `<pw>` is printed today by `TCPClient.send` (`_send_login` is not sent `loggable=False`): #14.
- a2wsgi runs the Flask handler in `contextvars.copy_context()`, so a context variable set by an ASGI middleware reaches
  the handler thread.

## Open questions

None.

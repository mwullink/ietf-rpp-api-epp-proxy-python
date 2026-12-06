# Security: project specifics

Generic rules are in [security.md](security.md).

## Invariants

- HTTP Basic credentials are passed straight through as the EPP `clID`/`pw`, or the RRI LOGIN `user`/`password`.
  They are the registrar's registry credentials, so treat them as high-value secrets. No log shows a secret of the
  registry protocols: the `RedactingFilter` on every log handler (`main.configure_logging`) replaces, by regex on the
  output, the EPP `pw` and `newPW` (the login and every authInfo) and the RRI `password` (LOGIN), `authInfo` (CHPROV,
  the recursive INFO) and the attribute `hash` (CREATE-AUTHINFO1) with `***` (#294,
  `unit/test_log_redaction.py`, `unit/test_rri_wire_logging.py`). A new secret of a protocol is a pattern in its
  `log_redaction.py`, never a choice of what to log. Personal data, verification information too, is logged as it is
  (the exchanges at DEBUG): the logs are personal data.
- The debug log of a request (`RPP-Debug`, #294) is off unless `rpp_debug_log_enabled`. It holds what the loggers
  logged while the client's own request was handled, redacted as every log, and goes to that client only. It holds the
  registry's replies unreduced, so it shows a client what the proxy withholds from it: the recursive INFO of the
  verification process of another sponsor's domain carries the holders' handles and full verification information,
  which the response reduces to claims and result. A deployment therefore switches it on for test registries only.
- RRI locks a user for an hour after 10 failed LOGINs, and every HTTP Basic attempt with a wrong password for a user
  without a session costs one: anyone who can reach the proxy can lock a RegAcc out. Accepted as a known risk for
  now (docs/rri/refactoring.md §7). The integration suite never sends a wrong password for a test account: its
  failed logins are of a user the backend does not know (`unknown_user` of the environment).
- RRI message texts and arguments can hold personal data: the adapter logs the codes of a reply's warnings and
  errors only, and a queue message shows its type and the names of the domains and handles it is about.
- The SQLite demo backend holds the clients as `scrypt` hashes (`rpp_sqlite_clients`), compared with
  `hmac.compare_digest`, and a login of an unknown user costs the same as a known one's. A hash is a credential: it and
  the password are never logged. The demo passwords in `config/backends/sql.yaml` and `tests/integration/environments/sqlite-demo.yaml`
  are documented demo values and are never a deployment's. The authInfo of a planet is stored as given (a read shows it
  to its sponsor, as EPP does) and compared in constant time on a transfer request.
- The MTEST credentials are in `.env`, which is ignored by git; the runner reads it, the proxy never does.
- Every inbound and outbound RPP payload is validated with `validate_schema(...)`.
  See [architecture.project.md](architecture.project.md).

## Known debt

Read in the code, not reproduced.

- **Unescaped XML:** `_send_login` interpolates the username and password into the
  login XML ([epp_client.py:175](../../src/registry_adapter/epp/session/epp_client.py#L175)). (#9)
- **Raw exception text in 500 responses:** `rpp_operation` passes `detail=str(e)` in
  [operation.py](../../src/rpp/http/operation.py). (#15)

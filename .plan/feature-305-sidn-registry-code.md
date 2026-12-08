# feature/305-sidn-registry-code

Issue: #305 — SIDN Ext: return the Fury `ciraCode` in RPP error responses.

## Decisions (issue comments and maintainer)
- Namespace `urn:ietf:params:xml:ns:fury-2.1`; RPP member `registryCode` (integer), reason in `registryReason`.
- `<extValue><reason>` does not replace `<msg>`; one `extValue` per result.
- Members are returned only when `nl.sidn.rpp.epp` is active for the request.
- No code-list link in discovery for now.

## Tasks
- [x] Core: `ErrorResponse.extension_data` (keyed by extension id)
- [x] EPP: read `extValue` through an `ERROR_DATA` hook of the part
- [x] RPP: add members to the error object when the extension is active
- [x] Schema (both copies), extension doc, architecture doc
- [x] Unit tests (`tests/unit/test_sidn_epp_error_data.py`)
- [~] Checks: lint-imports 48 kept; new unit tests pass; 5 failures and the openapi collection errors also occur on main (local .env/venv); smoke and MTEST pending (no live backends here)
- [x] Draft PR #306

## Findings
- Generic error parsing names no extension: a part registers `ERROR_DATA(result)` (`epp_extensions/error_data.py`); `problem.py` renders the members for active extensions only.
- The bundle has no error-object definition to extend, so the schema gets a standalone `ext.sidn-epp.error` definition.
- Wire contract: new optional members `registryCode` (integer) and `registryReason`, only with the extension active.

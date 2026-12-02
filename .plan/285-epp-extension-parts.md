# #285 EPP backend: extension parts built on EPP extensions

## Tasks
- [x] 1. Layer 1: `registry_adapter/epp/epp_extensions/` (`EppExtension`, `sec_dns`, `idn`, `rgp`, `built_in`, `missing_extension`); domain commands use them; session takes the login URIs (default: built-in). Wire unchanged.
- [x] 2. Core: `DomainUpdate`, `HostUpdate`, `ContactUpdate` are `Extensible`; `ExtensionChange(before, after)`; `difference()` fills changed extensions, `changes_nothing()` reads them.
- [x] 3. Layer 2: `epp/extensions/__init__.py` (`PARTS = {}`), `epp/extension_part.py`, `member_hook.py`, `member_hooks.py`; gateways call hooks on create/info/update of domain, contact, host; 501 when the server lacks a part's EPP extension; `EppBackend.extension()`; login URIs and ns prefixes of the parts; warning at connect.
- [x] 4. main.py composition; import-linter contracts (epp layers, generic-not-extensions).
- [x] 5. Unit tests with a fake part (tests only).
- [x] 6. Docs: architecture.project.md; note on #284.
- [x] 7. Checks: lint-imports 47 kept; unit 3549 passed (+22 new, run separately; one fix: core named EPP in a docstring); MTEST reachable (one-case check passed), smoke 251 passed / 581 skipped incl. MTEST.
- [~] 8. Draft PR.

## Decisions (maintainer, 2026-12-02)
- Mapping and login URIs are code only; a part's EPP extension brings a default prefix that `rpp_epp_ns_map` overrides.
- A server lacking an EPP extension a part needs: 501 per request (`UNIMPLEMENTED_EXTENSION`) and a warning at login.
- Layer 2 tested with a fake part in the tests only; no real extension gets an EPP part.
- How-to: architecture here, a note on #284 for the guide.
- Full update: core change sets become `Extensible`, `extensions` holds `ExtensionChange(before, after)` per changed extension.
- Stale mutex of #286 (merged) removed with the maintainer's go-ahead.

## Findings
- Test imports of `SEC_DNS_EXTENSION`/`IDN_EXTENSION`/`RGP_EXTENSION` from `epp_client` change to the new modules (import lines only).

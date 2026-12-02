# #286 One extension mechanism for every data object

## Tasks
- [x] 1. Shared `MemberMappers`: add `changes`/`to_changes`, `scope`; `to_rpp` hands a mapper its own value (`obj.extensions.get(id)`); planets use it, its copy removed
- [x] 2. Core: `extensions: ExtensionValues` on Domain, DomainReplacement, Host, HostReplacement; Contact/ContactReplacement `Dict` → `ExtensionValues`
- [x] 3. Domain: DOMAIN_MEMBERS default merge; request contacts as typed `RequestContacts` of the rri extension; domain mappers carry `extensions` (create, read, PUT, PATCH, transfer)
- [x] 4. Host: HOST_MEMBERS, host mappers carry `extensions`
- [x] 5. RRI: one hook shape `MEMBERS = {object: hook}` (`read(data)`, `fields(value)`): contact, domainName, organisation, releaseProcess; domain gateway calls the domainName hooks; GENERAL_REQUEST/ABUSE out of generic RRI code
- [x] 6. Docs: architecture.project.md
- [x] 7. Checks: lint-imports, unit, smoke (incl. MTEST)

## Decisions (maintainer, 2026-12-01)
- Under a preset without the rri extension (`base` on RRI) a domain read no longer shows the request contacts as labelled `contacts`, and a PUT keeps them (absent entry = keep stored, as for contacts). The old behaviour was a bug.
- The planets' own MemberMappers is merged into the shared one in this issue.
- DomainUpdate/HostUpdate get no `extensions`: a patch of an extension member goes through the read (replacement).
- Host: no backend hooks are called (RRI has no host commands, SQLite no hosts, EPP is #285).

## Findings
## Open questions
- Planets' `scope` replaced by the same `stated` rule (entry with None removes; no entry keeps), so `PlanetReplacement`/`SatelliteReplacement` lost `scope`.
- `ExtensionValues` compares by its items (`eq=False`, `Mapping.__eq__`), so it equals a dict of the same values.
- rri-extension.md: changelog entry and a sentence in the mapping section for the base-preset fix.

## Checks
- lint-imports: 45 kept. Unit: 3550 passed.
- MTEST reachable (domain_availability::test3-a_label passed, 2026-12-02).
- Smoke `pytest -n 4 -m smoke tests/integration` (every environment in .env, MTEST included): 251 passed, 581 skipped.

## Review: base class for `extensions` (2026-12-02)
- `Extensible` (`core/model/shared/extensible.py`) declares `extensions` once; `ProvisioningObject` inherits it, the replacements, change sets, `Organisation` and `Release` inherit it directly.
- lint-imports: 45 kept. Unit: 3550 passed. Smoke skipped at the maintainer's request (no runtime change).

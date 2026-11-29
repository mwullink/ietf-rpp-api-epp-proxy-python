# Plan: #264 RRI split 4/5, generic verification extension

Branch `264-rri-split-verification` (holds the approved specification: d4ac656, 26a3b01, 6488702). Stacked on
`263-rri-split-release` (#270) -> #269 -> #268, all unmerged (#266 merged). The PR targets main; merge order #268, #269, #270, this.
Mutex taken (`.agent-sync.yml`, ignored by git).
Normative: docs/extensions/verification-extension.md, .spec/verification-extension.schema.json, docs/rri/rri-extension.md 0.4.0
(verification parts removed), docs/rri/rri-profile.md + .spec/rri-profile.schema.json, rri-preset.md, rri-strict-preset.md,
.spec/spec-issues.md. Coder tasks C1-C7: scratchpad spec-264-proposal.md section 6.

## Decisions (orchestrator, for the maintainer)

- New package `src/extensions/verification/` (structure of authinfo/release). Moved from `extensions/rri`: the contact `verifications`
  member mapper, Verification Information / Holder Verification models and DTOs, verificationProcess (read at latest) with its
  `processes` registration and profile leaf, `domainStatusMessage`, `contactVerificationMessage`. Its RRI part goes to
  `registry_adapter/rri/extensions/verification/` and into `PARTS`. Generic helpers of #263 are used (`MemberMappers` default merge,
  `ExtensionValues`, `MEMBERS` hooks via `hooks(parts, target)` for `contact`). verification must not import `extensions.rri`.
- Maintainer-accepted wire change (process rule 4): under `rri` an unknown evidence/method/claim/trustFramework or a sixth record
  reaches the registry and answers 400 02005 (never 500; xsdata `max_occurs` 5 and the string enum types must not raise before
  sending). Under `rri-strict` the profile refuses it with 422 02308 for create, PUT and PATCH (the separate `contact.update` check
  of a patch, architecture.project.md ~l.473, must apply the profile). No local DENIC check under `rri`. All tested.
- Schema copies equal `.spec` (rri and profile copies refreshed, verification new). `rri-profile.yaml` requiredExtensions + verification
  0.1.0; `rri-preset.yaml` adds verification 0.1.0 last; `config/backends/rri.yaml`, `deploy/ansible/configs/rri-mtest.yaml.j2`, README
  add `extensions.verification` last; PR body tells the maintainer to add it to inventories outside git (process rule 5).
- Tests: verification in NAMES/FOLDERS (test_extension_docs.py), EXTENSION_IDS (test_rri_profile_docs.py), the violating-example test
  maps `ext.verification.*` constrained definitions to the request definitions (Q5 A), fixtures listing the rri preset extensions,
  message fallback tests; `loggable=False` for verification data kept.
- Docs: architecture.project.md, security.project.md, overview.project.md, testing.project.md, README, copy_models.sh.

## Approach (coder)

- core `extensions/verification/core`: `extension_id.py`; model: `VerificationInformation`, `HolderVerification`,
  `VerificationProcess`, `ContactVerifications`, `DomainStatusMessageEvent`, `ContactVerificationMessageEvent`; port
  `VerificationProcessGateway`; `VerificationGateways(verification_processes)`; flow `read_verification_process`.
  `RriGateways` of rri drops `verification_processes`; `RriMessageKind` drops DOMAIN_STATUS_UPDATE / CONTACT_VERIFICATION_REQUIRED.
- rpp: DTOs, `verification_information.py`, `verification_process.py`, `verification_date_refused.py`, contact members mapper
  (`CONTACT_MEMBERS.add`, default merge), messages mapper, handler `domainNameVerificationProcesses_read`, openapi fragment
  (`ProcessPaths("verificationProcess", ...)`), schema copy, `register_verification.py` with PROCESSES
  `{"domainName": ("verificationProcess",)}`, `profile_layer`, leaf `domainName.processes.verificationProcess.operations`.
- RRI part `registry_adapter/rri/extensions/verification/`: `gateways(client, parts)`, `MEMBERS = {"contact": ...}` (read/fields as
  now), the verification-process INFO command and gateway, `MESSAGE_TYPES` (domainStatusUpdate, contactVerificationRequired).
  `records_of` stays shared inside this part; rri's `contact_members.py`, `verification_process/` and its message types are removed.
- Wire: only the extension ids in discovery/media-type parameters, the owner of the two messages, and the accepted change above.
- pyproject import-linter: layers, core-pure, rpp layers, `extension-core-layers`, `generic-extensions-not-rri` (verification added),
  message-extension contracts (it has messages, builds on them), `rri-extensions-core-only`.
- Checks C5/C6: unit tests with a fake reply for unknown evidence and a sixth record under rri (02005, no 500); profile 02308 for
  create, PUT, PATCH under rri-strict; once on MTEST (contact_verification group).

## Tasks

- [x] Plan checkpoint (approved)
- [x] Package, schema copies, registration, RRI part, rri slimmed
- [x] Configs, deploy template, presets, profile, README, copy_models.sh
- [x] Tests updated and new ones, docs, import-linter contracts
- [x] Checks (lint-imports, unit, smoke incl. MTEST reachability, contact_verification + verification_process on rri-mtest), draft PR

## Findings

- The hook machinery is generic already (#263): `RriContactGateway` reads `hooks(parts, "contact")`; the move is relocation plus the
  rri-specific contact members class becoming verification's.
- `verification_5_0` types: only `result` is an enum, claims/evidence/method/trustFramework are `str`, `max_occurs` is not enforced when
  serialising: a sixth record or an unknown value is sent unchanged (to verify by test).
- `CONTACT_CODES` already maps `63200041860..66` to 02005 and `…863`, `…867` to 02006.

## Open questions

- None blocking. Recommendation: keep `RriMessageKind` for expire/expireWarning only (as release left DOMAIN_TRANSIT out).

## Decisions (orchestrator, after the plan checkpoint)

- Approved. `RriMessageKind` keeps EXPIRE and EXPIRE_WARNING only (they move with #265). The recursive domain INFO is used only by the verification
  process (grep: authinfo and the domain INFO use `recursive=False`), so it stays in the verification RRI part; #278 may move it to a shared place.
- [x] MTEST reachable (domain_availability test3-a_label passed)

## Check results

- `lint-imports`: 45 kept, 0 broken. Unit: 3530 passed. MTEST reachability (`domain_availability` test3-a_label on rri-mtest): passed.
  Smoke (`pytest -n 4 -m smoke tests/integration`, covers MTEST): 251 passed, 581 skipped, 0 failed.
- `contact_verification` group on rri-mtest (includes the verification process, test6): 6 passed. test4 now also sends an evidence outside
  DENIC's list and six records: MTEST answers 400 `02005` for both (no 500).
- Defect fixed on the way: a PATCH of `/verifications` was checked against `contact.update` without the profiles, so `rri-strict` did not refuse
  values beyond DENIC's lists on a patch (the request went on and the stored contact was replaced). `contact_patch` now applies the profiles to the
  stated members (`validate_request_schema(..., member=)`); create and PUT already did.
- Wire change (accepted): rri: 400 `02005` from the registry for unknown evidence/method/claim/trustFramework and a sixth record (was 400 `02001`
  at schema validation); rri-strict: 422 `02308`.

## Review round 1 (fixes 1-6, no further defects open)

1. Violating examples of rri-profile.md carry the constrained definition and the refusal path; new example: contact.create with six verifications; test
   checks the tagged set equals the constrained set and the path. Side fix: `schema_scope._most_relevant` skips the root `unevaluatedProperties`
   error, which hid the refusing member (path was `$`, now `$.verifications[0].evidence`).
2. Valid PATCH under rri-strict test. 3. The date rule is in the RRI part (`VerificationDateRefused`, a ValueError too; the contact gateway turns an
   `UnsupportedFeature` of a hook into a refusal); the generic mapping only normalises t/z. 4-6 docs and comments.
- Re-run: lint-imports 45 kept; unit 3533 passed; smoke 251 passed, 581 skipped; contact_verification on rri-mtest 6 passed.
- Item 7 (domain patch profile checks, contact patch step order): separate issues, not fixed here.

## Review round 2 (no defects; five edits)

- Wire change added to the PR body for the maintainer's acceptance: (a) side fix, all presets: a 422 `02308` from a constraint composed in place at an
  extension definition names the member's path and the broken keyword instead of `$` / "unevaluatedProperties" (rri-strict verifications; the sqlite demo
  habitable-atmospheres now `$.atmosphere.pressure`); the code is unchanged; #244 (`false` sub-schema at `$`) is not affected. (b) A contact PUT with a
  verification date the RRI server cannot state answers 400 `02005` after one INFO (before: refused before the INFO); nothing is sent as UPDATE.
- Tests: habitable-atmospheres path and reason; PUT with an unstatable date. Docstring of `_most_relevant`; architecture doc sentence on `fields` hooks.
- Smoke and MTEST of be3dcd6 stand (the later changes are tests, a docstring and docs); lint-imports and unit rerun on the final code commit.

# Plan: #263 RRI split 3/5, generic release extension

Branch `263-rri-split-release` (holds the approved specification, commit fbc113c). Stacked on `262-rri-split-authinfo` (#269) ->
`267-backends-declare-extensions` (#268); #266 is merged. Merge order #268, #269, this. The PR targets main. Mutex taken.
Normative: docs/extensions/release-extension.md, .spec/release-extension.schema.json, docs/rri/rri-extension.md 0.4.0 (keepNameservers
via `rpp:extends`, the RRI release effects, appendix: absent/true -> disconnect="false", false -> "true"), rri-preset.md,
rri-strict-preset.md, .spec/spec-issues.md, gap-analysis.md.

## Decisions (orchestrator, for the maintainer)

- New package `src/extensions/release/` in the structure of authinfo; schema copy equal to `.spec/release-extension.schema.json`
  (rri's copy refreshed too). It moves from `extensions/rri`: the Release model, ReleaseGateway port, flow, DTO, mapping, handler, the
  `releaseProcess` OpenAPI paths, the `processes` registration under `domainName` with `profile_layer`/`profile_leaves`
  (`domainName.processes.releaseProcess.operations`, name unchanged), and `domainReleaseMessage`.
- The extension names no backend (#267): `io.github.pawel-kow.rpp.release` added to `registry_adapter/rri/extensions/__init__.py`
  PARTS; the RRI part (gateway, TRANSIT command, message type) moves to `registry_adapter/rri/extensions/release/`.
- release (and its RRI part) must not import `extensions.rri`: added to `generic-extensions-not-rri` and the layer contracts. rri
  may depend on release.
- `keepNameservers` hook: see Approach. Without rri the TRANSIT is sent with disconnect="false".
- `de.denic.rpp.rri` stays 0.4.0; rri-preset.yaml adds release 0.1.0 last; `config/backends/rri.yaml`,
  `deploy/ansible/configs/rri-mtest.yaml.j2` and README add `extensions.release` last (process.md rule 5); the PR body tells the
  maintainer to add `extensions.release` to inventories outside git.
- Wire contract unchanged except the extension ids in discovery and media-type parameters, and the owner of domainReleaseMessage.

## Approach (coder)

- core (release): `Release(keep_nameservers: bool = True)` (moved: the model of the process, request and read-back),
  `ReleaseGateway.create(name, release, client_transaction_id)`, `ReleaseGateways(releases)`, `ReleaseMessageEvent(object, notices)`
  (replaces rri's `NoticeMessageEvent`, whose only user is the release; `DOMAIN_TRANSIT` leaves `RriMessageKind`), flow
  `create_release(backend, name, release, ctid)`.
- Hook for members an extension adds to another's Process Object: `RELEASE_PROCESS_MEMBERS = MemberMappers(merge=...)` in
  `extensions/release/rpp/mapping/release_process_members.py`, the existing generic `rpp.mapping.shared.member_mappers.MemberMappers`
  as DOMAIN_MEMBERS/CONTACT_MEMBERS use it. A mapper's `to_model(present)` gives the `bool` keep-name-servers its members state; the
  `merge` builds the core `Release` from the results (no result: `Release()`, kept; several: kept only if every one keeps them);
  `to_rpp(release)` gives the members of the read from the `Release`. The typed value carried to the gateway is the core `Release`,
  which the RRI part of release reads (`disconnect = not release.keep_nameservers`), so the RRI part needs no rri import and a
  backend of another protocol reads the same value. rri registers `KeepNameserversMembers` (`extensions/rri/rpp/mapping/`,
  member `keepNameservers`) in `register_rri`. Its `to_rpp` always states the value that applied (as today), so a read of the
  create has `keepNameservers` also when the request had none.
- The `rpp:extends` key of rri names a definition that release defines with a prefix (`ext.release.releaseProcess.create`), so the
  mappers are asked with that name (`added_members`), not `releaseProcess.create`; the request is validated as before
  (`validate_request_schema("releaseProcess.create", rpp, extensions)` resolves to the composed definition).
- rri: loses model/port/flow/DTO/mapping/handler/message kind/event for release, keeps `keepNameservers` (mapper + schema members,
  which are in its `.spec` schema already); `RriGateways` drops `releases`; `RriMessageMapper` drops the notice event.
- Package OpenAPI fragment: `ProcessPaths("releaseProcess", "domainNameReleaseProcesses", ...)` via `rpp.schema.process_openapi`.
- RRI part `registry_adapter/rri/extensions/release/`: `gateways(client)`, TRANSIT command, `MESSAGE_TYPES` (DOMAIN_TRANSIT).
- pyproject: layers, core-pure, rpp layers, `extension-core-layers`, `generic-extensions-not-rri`, `message-extensions-independent`
  (release is not a message-only extension; it has `domainReleaseMessage` and builds on messages, so it joins the message-extension
  contracts as authinfo does), `rri-extensions-core-only` (register_release), messages-imports-no-dependent.
- Tests: release in NAMES/FOLDERS of test_extension_docs.py, RRI_PROFILE/RRI_EXTENSIONS, REPOSITORY_EXTENSIONS, preset and discovery
  fixtures; the release unit tests keep their cases with the new imports; new: release with rri accepts `keepNameservers`
  (false -> disconnect true, absent/true -> false); release alone (a preset without rri) refuses it with 400; the Effective Schema
  of a preset with rri composes `ext.release.releaseProcess.create` and `.read` with rri's members (the first extension that extends
  a prefixed Process Object definition of another one), and without rri has none; domainReleaseMessage falls back to a service
  notice under a preset without release; a profile layer test that the deep merge of #262 takes release's leaf with rri's and
  authinfo's.
- Docs: overview.project.md, architecture.project.md (structure, registered extensions, the hook, contracts), testing.project.md
  (release_process group names the release extension), README, copy_models.sh.
- Checks: lint-imports, unit, smoke incl. MTEST reachability; release_process cases test3..test6 are smoke; test1/test2 (they
  release a domain and stay on MTEST) are run on rri-mtest as the "release group" only if the maintainer agrees (see open question).

## Tasks

- [x] Plan checkpoint (approved; spec text read in full, no mismatch with the plan)
- [x] Package, schema copies, registration, RRI part, rri slimmed (WIP, see below)
- [x] Hook (maintainer's design, below); was blocked on the maintainer's design of a generic mechanism for an extension to extend another extension's object or process (replaces RELEASE_PROCESS_MEMBERS and the `keep_nameservers` field of the core `Release`)
- [x] Configs, deploy template, presets, README, copy_models.sh
- [x] Tests updated and new ones, docs, import-linter contracts
- [x] Checks, draft PR

## Findings

- `rpp.mapping.shared.member_mappers.MemberMappers` is generic and already takes `schema` names and filters by the preset's extensions; no
  new mechanism needed. The `rpp:extends` target with an owner `$id` is supported (`rpp/schema/extensions._target`, `owners`,
  `OfferedPresets._offer` refuses a preset with rri and without release); satellite-orbit uses it for an unprefixed target.
- The `release` RRI part cannot read a typed value of rri (contract `generic-extensions-not-rri`), hence the neutral `Release`.

## Open questions

- test1/test2 of `release_process` release a domain on MTEST (leaves the RegAcc, so excluded from smoke). Run them on rri-mtest for
  this change? Recommendation: yes, once, since the TRANSIT path is rewired (the hook decides `disconnect`); each leaves a released
  domain on MTEST.
- Several extensions stating `keepNameservers`: recommendation "kept only if every one keeps them" (no spec text; no such second
  extension exists).

## Decisions (orchestrator, after the plan checkpoint)

- Approved: hook via RELEASE_PROCESS_MEMBERS, core `Release(keep_nameservers=True)`, `ReleaseMessageEvent`; merge rule "kept only if every one keeps them" (docstring and architecture doc, no spec-issues entry); run release_process test1 and test2 once on rri-mtest, record the result here and in the PR.
- HOLD (maintainer): the hook is to be a generic mechanism for any extension's object or process, not a per-target registry, and no `keep_nameservers` in the generic release core. Design pending; do not implement the hook further.

## State at the hold (WIP commit)

Done: src/extensions/release/ (core, rpp, schema copy, registration, handler, message mapper), RRI part registry_adapter/rri/extensions/release/, PARTS, rri slimmed, rri schema refreshed, rri-preset.yaml, configs/README/copy_models.sh, pyproject contracts (lint-imports: 44 kept), docs (overview, architecture, testing), test lists, new tests/unit/test_release_extension.py, fixtures.
Interim hook (to be replaced): `extensions/release/rpp/mapping/release_process_members.py` (MemberMappers), `extensions/rri/rpp/mapping/keep_nameservers_members.py`, `Release.keep_nameservers`.
Unit run (before some test edits): 22 failed, 3465 passed. Failures: tests that build a preset with rri without release (test_offered_presets, test_rpp_extensions, test_authinfo_extension, test_schema_scope, test_rri_auth_info_process, test_rri_messages) need release added to their extension tuples; test_extension_docs release invalid example `releaseProcess.create` with `processId` is accepted (the definition has no `processId`, only `unevaluatedProperties` rejects it; check how the doc test validates). Not yet run: smoke, MTEST reachability, release_process test1/test2 on rri-mtest, draft PR.

## Decision (maintainer, via orchestrator): the generic hook mechanism

Each owner keeps its own registry of extenders; the helper code is common. (1) `MemberMappers` has a default merge `by_extension`
(`{extension id: typed value}`); owner merges that reproduced it are removed (contact, organisation); the domain keeps its role join.
(2) Shared carrier `core/model/shared/extension_values.py` `ExtensionValues(extensions: Mapping[str, object])`: `Release.extensions` and
`Organisation.extensions` hold it; no `keep_nameservers` in the generic release core or its RRI part; the "kept only if every one keeps
them" rule and its test are dropped. rri's typed value is `KeepNameservers` (extensions/rri/core/model). (3) `RriExtensionPart.members`
(module attribute `MEMBERS`, `{target: hook}`) replaces `contact_members`/`organisation_members`; `hooks(parts, target)` looks them up;
targets `contact`, `organisation`, `releaseProcess.create`; `gateways(client, parts)`; release's TRANSIT sends `disconnect="false"`
unless a hook states fields; rri's hook (`registry_adapter/rri/extensions/rri/release_members.py`) gives `disconnect = not value`.
(4) No wire change.

## Findings (tests)

- The invalid example `releaseProcess.create` with `processId` is invalid in spec and schema (the create definition has no
  `processId`; `unevaluatedProperties` refuses it). The doc test expected a jsonschema ValidationError, but the validator raises
  a ValueError "Undeclared property" for it: the test is fixed to accept that, not the spec or schema.
- 22 failing tests were presets or extension tuples with rri and without release (rri extends a release definition): release added.

## Check results (commit of the hook, no code edits during the run)

- `lint-imports`: 44 kept, 0 broken. Unit: 3495 passed.
- MTEST reachability (`domain_availability` test3-a_label on rri-mtest): passed. Smoke (`pytest -n 4 -m smoke tests/integration`, covers MTEST): 251 passed, 581 skipped, 0 failed.
- release_process group on rri-mtest, once (all 6 incl. test1 release keeps and test2 release without keeping the name servers, which release real MTEST domains): 6 passed.

## Review round 1 (no defects; fixes applied without another round)

Docs (`gateways(client, parts)`, `MEMBERS`), `ExtensionValues` a real `Mapping` with a unit test, `RriExtensionPart.gateways` annotation, the
doc test's `ValueError` check made exact. lint-imports and the full unit run were repeated on the final code commit; the smoke and MTEST
runs of the previous commit stand (docs, a type annotation, a Mapping base and a test changed).

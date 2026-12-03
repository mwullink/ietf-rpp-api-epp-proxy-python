# Plan: #265 RRI split 5/5: delegation check process with retry

Branch `265-rri-split-delegation-check` (from main 0a4d89b, spec already committed). The orchestrator holds the mutex
(`.agent-sync.yml`, never committed, removed by the coder only at the very end). Spec (normative):
`docs/extensions/delegation-check-extension.md`, `docs/rri/rri-extension.md` (appendix "Delegation Check Process Object").
Guide followed: `docs/dev/writing-an-extension.md`; models: `src/extensions/release`, `src/extensions/verification` and their RRI parts.

## Decisions (maintainer, fixed)
- Extension `io.github.pawel-kow.rpp.delegation-check` 0.1.0, `src/extensions/delegation_check/`, RRI part
  `registry_adapter/rri/extensions/delegation_check/`, listed in the RRI `PARTS`; the extension names no backend.
  Versions elsewhere unchanged (rri 0.4.0, presets/profile 1.0).
- Process Object `delegationCheckProcess`, members `result` (`failed`|`passed`), `deletionDeadline`.
- Read at `latest`: 200 `failed` + `deletionDeadline` (RRI `domain:expire`); 404/02303 when the domain is not RRI `failed`.
- Create (retry): 200, no Location, `result: passed`. RRI: domain INFO, then UPDATE with the same full state
  (`domain_from_rri` / `state_of_domain` with the domain hooks / `rri_domain_update`); two commands, not atomic.
  Failing check 422/02306 with the predelegation codes 53300102902, 53300102912, 56300108812, 63300102913 mapped locally
  (`CODES`, as release); 53300100021 stays unmapped (500). Not `failed`: 409/02304, nothing sent after the INFO.
- Only the sponsoring client: 403/02201 on Read and Create, checked before the state.
- `domainExpiryWarningMessage`, `domainExpiryMessage` (RRI expireWarning/expire) move from extensions/rri to this
  extension, same wire except the extension id; removed with `rpp:messages` from the rri schema.
- Presets `rri` and `rri-strict` compose the extension; EPP and sqlite do not hold it.
- Integration (MTEST): failed domain via failing name servers (env `failed_dns_status`, as domain_create/test43): read 200
  failed + deadline, retry 422; read of a non-failed domain 404; retry of a non-failed domain 409; non-sponsor if feasible.
  The passing retry is unit-tested only.

## Approach
Core (`core/`, pure): `DelegationCheck` (model: `sponsor_id`, `failed`, `deletion_deadline`, opaque `held` that only the
adapter reads, like `Domain.carried_over`), `DelegationCheckGateway` port with `info(name)` and `repeat(name, check)`,
`DelegationCheckGateways`, flows `read_delegation_check` and `repeat_delegation_check` (sponsor 403, not failed 404/409,
then the gateway). The flows own the order: sponsor first, then state. The gateway's `repeat` gets what `info` returned,
so RRI sends INFO once, then UPDATE.
RPP (`rpp/`): DTO `RPPDelegationCheckProcess`, mapping `delegation_check_process.model_to_rpp` (validates
`delegationCheckProcess.read`), `DelegationCheckMessageMapper` for the two message types (from `extensions/rri`),
OpenAPI fragment with `process_paths` (read at latest, create without Location), handlers
`domainNameDelegationCheckProcesses_read/_create`. Schema `.spec/delegation-check-extension.schema.json` already
exists? -> check; copied by `copy_models.sh`. Profile layer: `processes.delegationCheckProcess.operations: [create, read]`,
leaf `domainName.processes.delegationCheckProcess.operations`.
RRI part: `info` command (domain INFO, `domain_from_rri` with the domain hooks -> `Domain` kept in `held`; failed =
`StatusType.FAILED` of the INFO itself, not the RPP label), `repeat` (UPDATE through `state_of_domain` +
`rri_domain_update` with `CODES` for the four predelegation codes -> PARAMETER_VALUE_POLICY_ERROR), `messages.py`
(expireWarning/expire -> `BulkMessageEvent`-like event of this extension's core), `gateways(client, parts)`
(MemberHooks over `parts` for `domainName`), registered in `PARTS`.
rri extension: delete `BulkMessageEvent`, `RriMessageKind`, `RriMessageMapper`, `registry_adapter/rri/extensions/rri/messages.py`
and its `MESSAGE_TYPES`; remove `rpp:messages` and the two definitions from `rri-extension.schema.json` (.spec and copy).

## Structural changes (new modules and contracts; need approval)
New packages `src/extensions/delegation_check/` (core/model, ports, flows; rpp/dto, mapping, handlers, schema) and
`src/registry_adapter/rri/extensions/delegation_check/` (+ `commands/delegation_check/`). pyproject import-linter:
add the extension to the layers contract (own `extension-layers-delegation-check`), `extension-rpp-layers`,
`extension-core-layers`, `extension-core-pure`, `generic-extensions-not-rri`, `message-extensions-independent`,
`messages-imports-no-dependent`, `rri-extensions-core-only` and the RRI part where the others are listed.
Also: `copy_models.sh`, `config/backends/rri.yaml`, `deploy/ansible/configs/rri-mtest.yaml.j2`, README
(`extensions.delegation_check` in `rpp_extensions`: maintainer must add it to the inventories outside git),
`rri-preset.yaml`, `rri-strict-preset.yaml`, `docs/agents/*.project.md` where they list extensions, tests.

## Decisions of the orchestrator (after the plan)
- Plan approved with the structural changes. I write `.spec/delegation-check-extension.schema.json` from the spec's definitions
  (done, assembled from the `<!-- definition -->` blocks) and add the extension to `test_extension_docs.py`.
- Q1: one INFO then the UPDATE; `DelegationCheck` carries the typed core `Domain` (not an opaque `held`); `repeat` builds the state
  with `state_of_domain` and the domain hooks; unit test that INFO -> state -> UPDATE fields equal what the INFO held.
- Q2: `failed` from the raw RRI status. Q3: sponsor (case-insensitive) and state checks in the core flows.
- Q4: non-sponsor case as registrar b (read and retry), selector-gated; dropped quietly where not available.
- PR body tells the maintainer: inventories outside git need `extensions.delegation_check` in `rpp_extensions`.

## Tasks
- [x] Plan, approval
- [x] Schema copy, extension package (core, rpp, register), `PARTS`, config, preset, contracts
- [x] RRI part: info, repeat, messages, gateways; remove the moved pieces from extensions/rri
- [x] Unit tests: flows, mapping, wire (read, create passing, failing 422, not failed 409/404, non-sponsor 403, messages)
- [x] Update affected existing tests (rri messages, presets wire, discovery, docs checks)
- [x] Integration cases (not run yet) `delegation_check_process`
- [x] Docs, checks
- [~] Draft PR

## Findings
- ResultCodes exist: AUTHORIZATION_ERROR 2201, OBJECT_DOES_NOT_EXIST 2303, OBJECT_STATUS_PROHIBITS_OPERATION 2304,
  PARAMETER_VALUE_POLICY_ERROR 2306 (422 in `rpp/http/problem.py`).
- `domain_from_rri` already maps `failed` to `inactive` with `status_due`; the process does not rely on that label.

## Open questions (with recommendation)
1. Opaque `held` in the core model so `repeat` reuses the INFO (recommended) vs a second INFO in `repeat` (three commands).
2. Failed state from the raw RRI `status` of the INFO in the part (recommended) vs the RPP label `inactive`.
3. Sponsor/state checks in the core flows (generic, recommended) vs in the gateway.

## Findings from MTEST (2026-12-02)
- The UPDATE of a `failed` domain whose name servers still fail is NOT refused: result `success`, the domain stays `failed` with the
  same deadline, and the reply has the warnings 33300102900 ("Domain Status is failed", the deadline as argument) and the
  predelegation codes (53300102912) as `warning`. The first CREATE likewise answered `success` with `error` level messages. The
  spec appendix says the registry refuses the UPDATE with a predelegation code (that holds for a connected domain,
  domain_update/test48). Implemented: a success whose messages hold 33300102900 or a predelegation code is a failed check (422
  02306, domain unchanged), plus the mapping of the codes in `CODES` for a refused UPDATE. The RRI appendix text of
  docs/rri/rri-extension.md was corrected by the spec writer (8c9897f); d5389bb changed the generic Create text to allow changes of provMetadata
  (the domain's `changed` date does change on MTEST, see below).
- The group of the integration cases is `delegation_check`: `{random_name}` holds the group name and a handle is limited to 66
  characters (`delegation_check_process` gave 68).

## Check results (2026-12-02)
- MTEST reachable (one-case command passed). `lint-imports`: 48 kept, 0 broken.
- Unit: 3666 passed. Smoke (`RPP_TEST_ENV=rri-mtest pytest -n 4 -m smoke tests/integration`, covers MTEST): first run 53 passed, 2
  failed (draft_discovery/test1 and preset_read/test1 list the extensions: fixed, delegation-check added); both rerun: 5 passed.
  The new group `delegation_check`: 4 passed on MTEST (test1 and test4 need a failed domain).
- Epp-docker not run (smoke limited to rri-mtest; the change touches no EPP code).
- Observed on MTEST (delegation_check/test1, 2026-12-02): a failed retry (UPDATE accepted with the warnings) DOES change the domain's
  `changed` date (provMetadata.upDate 20:45:56 before, 20:46:03 after), and not the deletion deadline (20:45:56 + 1 day, read before and
  after). test1 asserts the deadline is unchanged (capture), not upDate. testing.project.md corrected: the refusal 53300102912 holds for a
  connected domain; a failed domain's UPDATE is accepted.

## Review round 1 (PR #293, head 45b9f1e)
Done: sponsor_id explicit (None when the INFO has no regAcc; None + not failed answered by the state, None + failed 403), architecture
note on the success-with-warnings detection, predelegation code preferred in the problem, glue/DNSKEY round trip asserted with written-out
values, unrelated warning is a pass, `no_dns_data` shared in `rri/commands/domain/common.py`, unused test helper removed, PR body updated.

## Final checks on cf8fac5 (2026-12-03, no edits during the run)
MTEST reachable. `lint-imports`: 48 kept, 0 broken. Unit: 3670 passed. Smoke over every environment in .env (MTEST included):
255 passed, 609 skipped, 0 failed.

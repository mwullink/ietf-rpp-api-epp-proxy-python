# #284 Developer guide: writing an extension end to end

Branch `284-extension-dev-guide` (worktree `.claude/worktrees/284`), from main 4795ecc.

## Decisions (maintainer, 2026-12-02)
- The worked example is real code (1b): the test extension `org.example.colour` in `tests/helper/colour/`, a string member
  `colour` of domainName (and contact, host), its EPP part the former `tests/helper/epp_colour_part.py`. The guide's code blocks
  are excerpts checked verbatim by `tests/unit/test_dev_guide.py`; `test_colour_extension_wire.py` runs it through `main.compose`.
- AGENTS.md gets a generic "Developer guides → docs/dev/" row (2a); `documentation.project.md` (new) holds the mechanisms list.

## Findings
- SQLite holds none of the drafts' objects, so its part cannot hold a domainName member: the guide points to planet_atmosphere.
- The server's layer states `presets` in full and replaces what an extension adds: a deployment lists the extension's preset there.

## Tasks
- [x] Colour test extension, wire test, excerpt test
- [x] docs/dev guide, documentation.md rule, documentation.project.md, AGENTS.md row, architecture.project.md links
- [x] Checks: lint-imports (47 kept), unit tests (3617 passed), smoke suite (251 passed, 581 skipped; a first run was cut off at 95% with errors that the rerun did not repeat). No change to src/, so no MTEST run (step 4)
- [~] Draft PR

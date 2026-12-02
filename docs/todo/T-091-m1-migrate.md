---
id: T-091
title: "Build polaris migrate with checksum refusal of edited migrations"
status: not_started
priority: P0
produces: [polaris/db/migrate.py, tests/integration/test_migrate.py, docs/security/controls.md]
blocked_by: [T-088]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-091 — Build polaris migrate with checksum refusal of edited migrations

## Goal

Migrations run once, in order, and an edited merged migration is refused.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Changing one byte of an applied migration makes `polaris migrate` fail.
- [ ] Runs as `polaris_migrator`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming supports S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `polaris migrate` refuses edited migrations by checksum.
- Security invariant(s): supports S5.

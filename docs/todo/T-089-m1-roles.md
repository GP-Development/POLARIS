---
id: T-089
title: "Add the polaris_migrator and agent_ro roles and their grants"
status: not_started
priority: P0
produces: [migrations/0001_init.sql, tests/integration/test_schema.py, docs/security/controls.md]
blocked_by: [T-088]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-089 — Add the polaris_migrator and agent_ro roles and their grants

## Goal

Each role can do only its job: DDL for the migrator; SELECT on status views and INSERT on proposals for agent_ro.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `polaris_rw` is created only if missing (ADR 0002 cross-step note).
- [ ] Tests show agent_ro cannot read base tables or write anything but proposals.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming supports S1 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Roles: `polaris_rw`, `polaris_migrator` (DDL only), `agent_ro` (SELECT on `status` views, INSERT on proposals).
- Security invariant(s): supports S1.

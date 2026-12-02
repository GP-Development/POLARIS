---
id: T-090
title: "Add pg_hba and pg_ident lines for the new roles"
status: not_started
priority: P0
produces: [deploy/system/postgresql/pg_hba.conf, deploy/system/postgresql/pg_ident.conf, tests/unit/test_host_config_parsers.py, docs/runbook.md]
blocked_by: [T-089]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-090 — Add pg_hba and pg_ident lines for the new roles

## Goal

Each OS user maps to exactly the role it needs, still socket-only and peer auth.

## Who does it

**Both**

ADR 0002: the new roles need their own `pg_hba`/`pg_ident` lines, which are `deploy/system/` files the owner applies.

- Claude Code: writes the lines, tests and runbook change.
- Owner: applies them on the host.

## Definition of done

- [ ] The parser test loads the new lines.
- [ ] The owner has applied them and `psql` as each user gets the right role.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming supports S1 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Roles (host mapping)
- Security invariant(s): supports S1.

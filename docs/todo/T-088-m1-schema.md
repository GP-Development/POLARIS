---
id: T-088
title: "Write migration 0001_init.sql with the core tables"
status: not_started
priority: P0
produces: [migrations/0001_init.sql, tests/integration/test_schema.py]
blocked_by: [T-002, T-004]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-088 — Write migration 0001_init.sql with the core tables

## Goal

Every table M1 to M3 needs exists in one reviewed SQL file.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Tables: projects, repos, tasks, jobs, events, side_effects, commands, approvals, proposals, reviews, quota_windows, usage, leases, deployments, schema_migrations.
- [ ] A test applies it to a throwaway database.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Schema `0001_init.sql` — projects, repos, tasks, ...

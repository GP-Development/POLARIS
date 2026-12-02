---
id: T-004
title: "Add a throwaway PostgreSQL harness for tests"
status: not_started
priority: P0
produces: [tests/conftest.py, .github/workflows/host-config-check.yml]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "Build approach"
---

# T-004 — Add a throwaway PostgreSQL harness for tests

## Goal

Every database test runs against a real, empty PostgreSQL that is thrown away afterwards.

## Who does it

**Both**

Build approach: 'pytest; throwaway PostgreSQL'. CI needs PostgreSQL installed, and changing a CI workflow needs an ADR and a controls row the owner decides on (CLAUDE.md section 6).

- Claude Code: writes the fixture and the CI change.
- Owner: accepts the CI change and its ADR.

## Definition of done

- [ ] A test fixture starts and drops a throwaway database.
- [ ] It listens on a Unix socket or localhost only, with a random per-run password, and is torn down after.
- [ ] CI runs it with no network database and no stored secret.
- [ ] Any workflow change has its ADR and controls row, with actions pinned by full SHA.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Build approach table: Tests row

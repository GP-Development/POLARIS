---
id: T-174
title: "Build the nightly pg_dump | age backup with the instance config"
status: not_started
priority: P0
produces: [polaris/deploy/backup.py, tests/unit/test_backup.py, docs/runbook.md]
blocked_by: [T-141, T-024]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-174 — Build the nightly pg_dump | age backup with the instance config

## Goal

Each night an encrypted backup of the database and config is made.

## Who does it

**Both**

The code is repo work; it needs the age public key on the host and age installed (the owner's call).

- Claude Code: writes the backup code.
- Owner: installs age and the public key.

## Definition of done

- [ ] The output is age-encrypted; no plaintext dump stays on disk (test).
- [ ] The owner has installed age.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Nightly backup — `pg_dump | age` plus the instance config

---
id: T-175
title: "Upload backups with the create-only credential"
status: not_started
priority: P0
produces: [polaris/deploy/backup.py, tests/unit/test_backup.py]
blocked_by: [T-174, T-022]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-175 — Upload backups with the create-only credential

## Goal

Backups leave the host and the host cannot delete them.

## Who does it

**Both**

Uses a credential only the owner places in `/etc/polaris/secrets/`.

- Claude Code: writes the upload code.
- Owner: places the credential.

## Definition of done

- [ ] Upload goes through one HTTP wrapper with timeouts (fake storage in tests).
- [ ] The owner has placed the credential file.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: uploaded to object storage

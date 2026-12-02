---
id: T-176
title: "Write the nightly backup timer unit"
status: not_started
priority: P0
produces: [deploy/system/systemd/polaris-backup.timer, deploy/system/systemd/polaris-backup.service, tests/unit/test_host_config_static.py]
blocked_by: [T-174]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-176 — Write the nightly backup timer unit

## Goal

Backups run every night without anyone remembering.

## Who does it

**Both**

A `deploy/system/` unit the owner applies.

- Claude Code: writes the units.
- Owner: installs them.

## Definition of done

- [ ] Parser test passes.
- [ ] The owner has installed the timer.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Nightly backup (schedule)

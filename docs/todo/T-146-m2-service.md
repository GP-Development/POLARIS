---
id: T-146
title: "Write the polaris.service unit"
status: not_started
priority: P0
produces: [deploy/system/systemd/polaris.service, tests/unit/test_host_config_static.py, docs/runbook.md]
blocked_by: [T-141]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-146 — Write the polaris.service unit

## Goal

The reconciler runs as a hardened service as user `polaris`.

## Who does it

**Both**

A `deploy/system/` unit the owner applies.

- Claude Code: writes the unit and tests.
- Owner: installs it.

## Definition of done

- [ ] `systemd-analyze verify` passes in a parser test.
- [ ] The owner has installed and started it.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Loop and lease — `polaris.service`

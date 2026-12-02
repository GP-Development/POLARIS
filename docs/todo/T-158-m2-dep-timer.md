---
id: T-158
title: "Write the self-deploy timer and service units"
status: not_started
priority: P0
produces: [deploy/system/systemd/polaris-deploy.timer, deploy/system/systemd/polaris-deploy.service, tests/unit/test_host_config_static.py, docs/runbook.md]
blocked_by: [T-141]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-158 — Write the self-deploy timer and service units

## Goal

Every 5 minutes, as `polaris`, POLARIS checks for a release.

## Who does it

**Both**

`deploy/system/` units the owner applies.

- Claude Code: writes the units and tests.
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

- Roadmap line covered: Self-deploy — timer every 5 min as `polaris`

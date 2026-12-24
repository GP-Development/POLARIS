---
id: T-052
title: "Write the job unit's filesystem sandbox settings"
status: done
priority: P0
produces: [deploy/system/systemd/polaris-job@.service, tests/unit/test_host_config_static.py, docs/security/controls.md]
blocked_by: [T-051]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-052 — Write the job unit's filesystem sandbox settings

## Goal

A job can write only its own folder and `~/.claude`, and cannot see `/etc/polaris`.

## Who does it

**Both**

Same file in `deploy/system/`; the owner applies it.

- Claude Code: writes the sandbox lines and their test.
- Owner: installs the unit.

## Definition of done

- [x] `ProtectSystem=strict`, `PrivateTmp=yes`, `ReadWritePaths` = the job folder and `~/.claude` only, `InaccessiblePaths=/etc/polaris`.
- [x] A static test asserts each value.
- [x] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S1 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `ProtectSystem=strict`, `ReadWritePaths` = that job's folder and `~/.claude` only, `InaccessiblePaths=/etc/polaris`
- Security invariant(s): S1.
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.

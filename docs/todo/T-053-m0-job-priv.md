---
id: T-053
title: "Write the job unit's user, privilege and resource limits"
status: in_progress
priority: P0
produces: [deploy/system/systemd/polaris-job@.service, tests/unit/test_host_config_static.py, tests/unit/test_host_config_parsers.py, docs/security/controls.md]
blocked_by: [T-052]
updated: 2026-12-02
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-053 — Write the job unit's user, privilege and resource limits

## Goal

A job runs as `claude-svc` with no extra rights and bounded memory and time.

## Who does it

**Both**

Same file in `deploy/system/`; the owner applies it.

- Claude Code: writes the lines, the static test and a parser test.
- Owner: installs the unit.

## Definition of done

- [ ] `User=claude-svc`, `NoNewPrivileges=yes`, empty capability set, `MemoryMax=1.5G`, `RuntimeMaxSec=3600`.
- [ ] `systemd-analyze verify` passes in a parser test.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S1 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `User=claude-svc`, `MemoryMax=1.5G`, `RuntimeMaxSec=3600`, `NoNewPrivileges=yes`, empty capability set
- Security invariant(s): S1.

---
id: T-056
title: "Extend the polkit rule to restart polaris.service"
status: not_started
priority: P0
produces: [deploy/system/polkit/50-polaris-jobs.rules, tests/unit/test_host_config_static.py]
blocked_by: [T-055, T-141]
updated: 2026-12-02
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-056 — Extend the polkit rule to restart polaris.service

## Goal

Self-deploy can restart the orchestrator, and still nothing else.

## Who does it

**Both**

Roadmap: '(from M2, also restart `polaris.service`)'. A `deploy/system/` change the owner applies.

- Claude Code: writes the change and test.
- Owner: applies it.

## Definition of done

- [ ] The rule also allows restart of exactly `polaris.service`.
- [ ] The test still refuses every other unit.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S11 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (from M2, also restart `polaris.service`)
- Security invariant(s): S11.
